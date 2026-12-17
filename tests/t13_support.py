"""T13: conjuntos sintéticos y expectativas independientes de las consultas SQL."""

from datetime import datetime
from uuid import UUID

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from t03_support import ticket_input
from t06_support import creation_api


COMBINED_QUERY = {
    "cliente": "déMO",
    "categoria": "RED",
    "prioridad": "alta",
    "desde": "2026-12-04T13:30:59Z",
    "hasta": "2026-12-04T11:00:00-03:00",
    "q": "SONDA",
}

# Orden y pertenencias declarados por los datos, sin llamar a filtros de la API.
COMBINATION_ORDER = [10, 8, 2, 3, 9, 1, 4, 5, 6, 7]
MATCHING_NUMBERS = {
    "cliente": {1, 2, 3, 5, 6, 7, 8, 9},
    "categoria": {1, 2, 3, 4, 6, 7, 8, 9},
    "prioridad": {1, 2, 3, 4, 5, 7, 8, 9},
    "desde": {1, 2, 3, 4, 5, 6, 8, 9, 10},
    "hasta": {1, 2, 3, 4, 5, 6, 7, 9},
    "q": {1, 2, 3, 4, 5, 6, 7, 8, 10},
}


def seed_combination_tickets(api, rows):
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
        # Inserción inversa para que los empates no dependan de la inserción.
        for number in range(len(rows), 0, -1):
            values = {
                "cliente": "cliente-DÉMO-01",
                "categoria": "Problemas de red",
                "prioridad": "alta",
                "titulo": "Revisar sonda sintética",
                "descripcion": "Descripción neutra sintética",
            }
            changes = dict(rows[number - 1])
            instant = datetime.fromisoformat(changes.pop("instant"))
            values.update(changes)
            ticket = Ticket.from_create(ticket_input(**values), clock=lambda: instant)
            ticket.id = UUID(int=number)
            writer.add(ticket)
    snapshot = api.snapshot()
    assert len(snapshot) == len(rows)
    return {number: snapshot[str(UUID(int=number))]
            for number in range(1, len(rows) + 1)}


@pytest.fixture
def combination_api(creation_api):
    rows = [
        {"instant": "2026-12-04T10:30-03:00"},  # Solo título; extremo inferior.
        {"instant": "2026-12-04T11:00-03:00", "titulo": "Título neutro",
         "descripcion": "Revisar SONDA sintética"},  # Solo descripción; extremo superior.
        {"instant": "2026-12-04T10:45-03:00", "descripcion": "Otra sonda"},
        {"instant": "2026-12-04T10:30-03:00", "cliente": "cliente-ajeno"},
        {"instant": "2026-12-04T10:30-03:00", "categoria": "Telefonía",
         "titulo": "Título neutro", "descripcion": "Otra SONDA"},
        {"instant": "2026-12-04T10:30-03:00", "prioridad": "baja"},
        {"instant": "2026-12-04T10:29-03:00", "titulo": "Título neutro",
         "descripcion": "Otra SONDA"},
        {"instant": "2026-12-04T11:01-03:00"},
        {"instant": "2026-12-04T10:45-03:00", "titulo": "Título neutro"},
        {"instant": "2026-12-04T12:00-03:00", "cliente": "cliente-ajeno",
         "categoria": "Telefonía", "prioridad": "baja", "titulo": "Título neutro",
         "descripcion": "Otra SONDA"},
    ]
    return creation_api, seed_combination_tickets(creation_api, rows)


@pytest.fixture
def combined_pagination_api(creation_api):
    rows = []
    for number in range(1, 126):
        # 45 coincidencias, con 15 tickets empatados en cada uno de tres minutos.
        minute = ["10:30", "10:45", "11:00"][(number - 1) // 15 % 3]
        row = {"instant": f"2026-12-04T{minute}-03:00"}
        if number % 3 == 0:
            row.update(titulo="Título neutro", descripcion="Revisar SONDA")
        elif number % 3 == 2:
            row["descripcion"] = "También sonda"
        if number > 45:
            field, value = [
                ("cliente", "cliente-ajeno"),
                ("categoria", "Telefonía"),
                ("prioridad", "baja"),
                ("instant", "2026-12-04T10:29-03:00"),
                ("instant", "2026-12-04T11:01-03:00"),
                ("titulo", "Título neutro"),
            ][(number - 46) % 6]
            row[field] = value
            if (number - 46) % 6 == 5:
                row["descripcion"] = "Descripción neutra"
        rows.append(row)
    tickets = seed_combination_tickets(creation_api, rows)
    expected = [tickets[number]
                for number in [*range(31, 46), *range(16, 31), *range(1, 16)]]
    return creation_api, expected
