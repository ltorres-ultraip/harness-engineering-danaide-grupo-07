"""T11: fechas sintéticas con fronteras, empates y cambios de día en SQLite."""

from datetime import datetime
from uuid import UUID

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from t03_support import ticket_input
from t06_support import creation_api


@pytest.fixture
def date_filter_api(creation_api):
    api = creation_api
    instants = [
        "2026-12-04T10:29:59.999999-03:00",
        "2026-12-04T10:30:00-03:00",
        "2026-12-04T13:30:59.999999Z",
        "2026-12-04T10:45:37-03:00",
        "2026-12-04T11:00:59-03:00",
        "2026-12-04T11:01:00-03:00",
        "2026-12-04T02:59:59Z",  # 03/12 23:59 en Buenos Aires.
        "2026-12-04T03:00:59Z",  # 04/12 00:00 en Buenos Aires.
        "2026-12-05T03:00:00Z",  # 05/12 00:00 en Buenos Aires.
        "2026-12-05T00:01:59-03:00",
    ]
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
        # La inserción inversa exige desempatar por ID, no por orden de inserción.
        for number in range(len(instants), 0, -1):
            instant = datetime.fromisoformat(instants[number - 1])
            ticket = Ticket.from_create(
                ticket_input(titulo=f"Fecha sintética T11 {number}"),
                clock=lambda: instant,
            )
            ticket.id = UUID(int=number)
            writer.add(ticket)
    snapshot = api.snapshot()
    assert len(snapshot) == len(instants)
    return api, {number: snapshot[str(UUID(int=number))]
                 for number in range(1, len(instants) + 1)}
