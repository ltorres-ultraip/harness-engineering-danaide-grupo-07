"""T02: dominio de prioridades; sin autenticación, rutas ni persistencia."""

import pytest
from pydantic import ValidationError

from app.schemas import TicketCreate


PRIORITIES = ("crítica", "alta", "media", "baja")


@pytest.fixture
def valid_payload():
    return {
        "cliente": "cliente-demo-01",
        "categoria": "Red sintética",
        "prioridad": "media",
        "titulo": "Incidente de prueba",
        "descripcion": "Descripción exclusivamente sintética.",
    }


@pytest.mark.parametrize("priority", PRIORITIES)
def test_r10_accepts_each_documented_priority(valid_payload, priority):
    valid_payload["prioridad"] = priority

    ticket = TicketCreate.model_validate(valid_payload)

    assert ticket.model_dump(mode="json") == valid_payload


@pytest.mark.parametrize("priority", ["urgente", "P1", "critica", "ALTA", " alta "])
def test_r10_rejects_unknown_priority_and_lists_allowed_values(valid_payload, priority):
    valid_payload["prioridad"] = priority

    with pytest.raises(ValidationError) as raised:
        TicketCreate.model_validate(valid_payload)

    errors = raised.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == ("prioridad",)
    assert all(allowed in errors[0]["msg"] for allowed in PRIORITIES)
