"""T09: colección SQLite sintética fija con empates entre páginas."""

from datetime import timedelta
from uuid import UUID

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from app.schemas import TicketList
from t03_support import ticket_input
from t06_support import assert_list_fields, creation_api


@pytest.fixture
def pagination_api(creation_api):
    api = creation_api
    # Reemplazar únicamente los datos de la base temporal de esta prueba.
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
        # Cinco minutos con 25 tickets cada uno. Insertar los IDs al revés
        # obliga a desempatar antes de cortar las páginas de tamaño 20.
        for number in range(125, 0, -1):
            instant = api.clock.now + timedelta(minutes=(number - 1) // 25)
            ticket = Ticket.from_create(
                ticket_input(titulo=f"Paginación sintética T09 {number}"),
                clock=lambda: instant,
            )
            ticket.id = UUID(int=number)
            writer.add(ticket)
    snapshot = api.snapshot()
    expected_ids = [
        str(UUID(int=number))
        for group in range(4, -1, -1)
        for number in range(group * 25 + 1, group * 25 + 26)
    ]
    assert len(snapshot) == len(expected_ids) == 125
    assert set(snapshot) == set(expected_ids)
    return api, [snapshot[ticket_id] for ticket_id in expected_ids]


def assert_page(response, expected, *, page=1, page_size=20):
    assert response.status_code == 200, response.text
    body = response.json()
    assert set(body) == set(TicketList.model_fields)
    listing = TicketList.model_validate(body)
    assert listing.total == len(expected), "El total corresponde a la consulta completa"
    start = (page - 1) * page_size
    assert_list_fields(body, expected[start:start + page_size], total=len(expected))
    assert len(listing.items) <= page_size
    return body
