"""T02: validación de entrada; el rechazo HTTP sin escritura se integra en T06."""

import pytest
from pydantic import ValidationError

from app.schemas import TicketCreate


FIELDS = ("cliente", "categoria", "prioridad", "titulo", "descripcion")
TEXT_FIELDS = ("cliente", "categoria", "titulo", "descripcion")


@pytest.fixture
def valid_payload():
    return {
        "cliente": "cliente-demo-01",
        "categoria": "Red sintética",
        "prioridad": "media",
        "titulo": "Incidente de prueba",
        "descripcion": "Descripción exclusivamente sintética.",
    }


@pytest.mark.parametrize("field", FIELDS)
def test_r08_rejects_omitted_required_field(valid_payload, field):
    del valid_payload[field]

    with pytest.raises(ValidationError) as raised:
        TicketCreate.model_validate(valid_payload)

    errors = raised.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == (field,)
    assert errors[0]["type"] == "missing"
    assert errors[0]["msg"]


@pytest.mark.parametrize("field", FIELDS)
@pytest.mark.parametrize(
    "invalid_value",
    [None, "", "   ", "\t\n", "\u00a0\u2003", 123, 1.5, True, [], {}],
    ids=["null", "empty", "spaces", "tabs-newline", "unicode-whitespace",
         "integer", "float", "boolean", "array", "object"],
)
def test_r08_rejects_empty_null_or_wrong_type(valid_payload, field, invalid_value):
    valid_payload[field] = invalid_value

    with pytest.raises(ValidationError) as raised:
        TicketCreate.model_validate(valid_payload)

    errors = raised.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == (field,)
    assert errors[0]["msg"]


@pytest.mark.parametrize("field", TEXT_FIELDS)
def test_r08_r05_preserves_valid_text_including_surrounding_whitespace(
    valid_payload, field
):
    valid_payload[field] = " \t\u00a0Texto sintético ñ 💧\u2003\n "

    ticket = TicketCreate.model_validate(valid_payload)

    assert ticket.model_dump(mode="json") == valid_payload


def test_r08_reports_all_missing_fields():
    with pytest.raises(ValidationError) as raised:
        TicketCreate.model_validate({})

    errors = raised.value.errors()
    assert {error["loc"] for error in errors} == {(field,) for field in FIELDS}
    assert all(error["type"] == "missing" and error["msg"] for error in errors)
