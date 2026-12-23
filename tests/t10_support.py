"""T10: datos sintéticos de filtros individuales sobre SQLite real."""

from datetime import timedelta
from uuid import UUID

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from t03_support import ticket_input
from t06_support import creation_api


def seed_tickets(api, rows):
    """Reemplaza solo datos temporales; no altera modelo ni conexiones de la API."""
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
        for number in range(len(rows), 0, -1):
            instant = api.clock.now + timedelta(minutes=(number - 1) // 3)
            ticket = Ticket.from_create(
                ticket_input(
                    titulo=f"DEMO RED sintético T10 {number}",
                    descripcion="DEMO RED solo en descripción sintética.",
                    **rows[number - 1],
                ),
                clock=lambda: instant,
            )
            ticket.id = UUID(int=number)
            writer.add(ticket)
    snapshot = api.snapshot()
    assert len(snapshot) == len(rows)
    return {number: snapshot[str(UUID(int=number))]
            for number in range(1, len(rows) + 1)}


@pytest.fixture
def field_filter_api(creation_api):
    # El orden temporal y los empates no coinciden con el orden de inserción.
    rows = [
        ("cliente-demo-01", "Problemas de red", "crítica"),
        ("PREFIJO-DEMO-02", "RED inalámbrica", "alta"),
        ("cliente-otro-03", "Periféricos", "media"),
        ("RED solo cliente", "DEMO solo categoría", "baja"),
        ("cliente-demo-05", "Problemas de disco", "crítica"),
        ("cliente-otro-06", "Red sintética", "alta"),
        ("demo", "red", "media"),
        ("otro", "Batería", "baja"),
    ]
    entries = [dict(zip(("cliente", "categoria", "prioridad"), row)) for row in rows]
    return creation_api, seed_tickets(creation_api, entries)
