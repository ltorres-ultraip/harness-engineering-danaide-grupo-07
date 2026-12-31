"""T08/R18: fecha descendente y UUID ascendente en cada empate."""

from datetime import timedelta
from uuid import UUID

import pytest
from sqlalchemy.orm import Session

from app.models import Ticket
from t03_support import ticket_input
from t04_support import ROLES
from t06_support import assert_list_fields, creation_api, headers


@pytest.mark.parametrize("role", ROLES)
def test_r18_list_orders_dates_descending_and_tied_ids_ascending(creation_api, role):
    api = creation_api
    previous_id = next(iter(api.snapshot()))
    # Orden de inserción deliberadamente distinto del orden esperado.
    # Dos minutos tienen empates y los IDs contradicen el orden por fecha.
    schedule = [(30, 2), (80, -1), (90, 1), (20, 1), (50, 1), (10, 2)]
    with Session(api.engine) as writer, writer.begin():
        for number, minutes in schedule:
            instant = api.clock.now + timedelta(minutes=minutes)
            ticket = Ticket.from_create(
                ticket_input(titulo=f"Orden sintético T08 {number}"),
                clock=lambda: instant,
            )
            ticket.id = UUID(int=number)
            writer.add(ticket)
    before = api.snapshot()
    expected = [str(UUID(int=n)) for n in (10, 30, 20, 50, 90)]
    expected += [previous_id, str(UUID(int=80))]
    assert set(expected) == set(before)

    with api.client() as client:
        # Repetir la consulta sobre el mismo conjunto debe conservar el orden.
        for _ in range(2):
            response = client.get("/tickets", headers=headers(api.records[role]))
            assert response.status_code == 200, response.text
            body = response.json()
            assert [item["id"] for item in body["items"]] == expected
            assert body["total"] == len(expected)
            assert_list_fields(body, [before[ticket_id] for ticket_id in expected])
    assert api.snapshot() == before
