"""T12: textos sintéticos en SQLite, sin sustituir la búsqueda de la API."""

from datetime import timedelta
from uuid import UUID

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from t03_support import ticket_input
from t06_support import creation_api


def seed_search_tickets(api, rows):
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
        for number in range(len(rows), 0, -1):
            instant = api.clock.now + timedelta(minutes=(number - 1) // 3)
            values = {"titulo": "Título neutro", "descripcion": "Descripción neutra"}
            values.update(rows[number - 1])
            ticket = Ticket.from_create(ticket_input(**values), clock=lambda: instant)
            ticket.id = UUID(int=number)
            writer.add(ticket)
    snapshot = api.snapshot()
    assert len(snapshot) == len(rows)
    return {number: snapshot[str(UUID(int=number))]
            for number in range(1, len(rows) + 1)}


@pytest.fixture
def search_api(creation_api):
    rows = [
        {"titulo": "Impresora sin conexión"},
        {"descripcion": "Revisar IMPRESORA del laboratorio sintético"},
        {"titulo": "impresora", "descripcion": "Impresora y otra impresora"},
        {"cliente": "cliente-impresora", "categoria": "impresora"},
        {"titulo": "preimpresorasufijo"},
        {"descripcion": "prefijoimPResorasufijo"},
    ]
    return creation_api, seed_search_tickets(creation_api, rows)
