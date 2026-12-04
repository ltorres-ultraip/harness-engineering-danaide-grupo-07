"""T02: límites en caracteres, sin truncar ni recortar para admitir una entrada."""

import pytest
from pydantic import ValidationError

from app.schemas import TicketCreate


LIMITS = [("cliente", 255), ("categoria", 255), ("titulo", 200),
          ("descripcion", 32_767)]


@pytest.fixture
def valid_payload():
    return {
        "cliente": "cliente-demo-01",
        "categoria": "Red sintética",
        "prioridad": "media",
        "titulo": "Incidente de prueba",
        "descripcion": "Descripción exclusivamente sintética.",
    }


@pytest.mark.parametrize("field,limit", LIMITS)
@pytest.mark.parametrize("character", ["a", "ñ", "💧"], ids=["ascii", "accent", "emoji"])
@pytest.mark.parametrize("at_maximum", [False, True], ids=["one", "maximum"])
def test_r09_accepts_one_character_and_exact_maximum_without_changing_text(
    valid_payload, field, limit, character, at_maximum
):
    valid_payload[field] = character * (limit if at_maximum else 1)

    ticket = TicketCreate.model_validate(valid_payload)

    assert ticket.model_dump(mode="json") == valid_payload


@pytest.mark.parametrize("field,limit", LIMITS)
@pytest.mark.parametrize("character", ["a", "ñ", "💧"], ids=["ascii", "accent", "emoji"])
def test_r09_rejects_maximum_plus_one_and_identifies_field_and_limit(
    valid_payload, field, limit, character
):
    valid_payload[field] = character * (limit + 1)
    original = valid_payload.copy()

    with pytest.raises(ValidationError) as raised:
        TicketCreate.model_validate(valid_payload)

    errors = raised.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == (field,)
    assert str(limit) in errors[0]["msg"]
    assert valid_payload == original


def test_r09_counts_surrounding_spaces_in_received_title(valid_payload):
    valid_payload["titulo"] = " " + "a" * 199 + " "

    with pytest.raises(ValidationError) as raised:
        TicketCreate.model_validate(valid_payload)

    errors = raised.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == ("titulo",)
    assert "200" in errors[0]["msg"]
