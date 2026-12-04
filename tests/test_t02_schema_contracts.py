"""Contratos de T02; no prueban generación, listado HTTP ni manejo HTTP de errores."""

import pytest
from pydantic import ValidationError

from app.schemas import ErrorResponse, TicketCreate, TicketDetail, TicketList


@pytest.fixture
def stored_ticket():
    # Los datos ya vienen generados: su generación y persistencia corresponden a T03.
    return {
        "cliente": "cliente-demo-01",
        "categoria": "Red sintética",
        "prioridad": "crítica",
        "titulo": "Incidente de prueba",
        "descripcion": "Descripción exclusivamente sintética.",
        "id": "00000000-0000-4000-8000-000000000001",
        "fecha_creacion": "2026-12-04T10:30:00-03:00",
        "estado": "abierto",
        "nivel_soporte": 1,
        "asignacion": None,
    }


def test_t02_creation_and_detail_have_separate_field_contracts(stored_ticket):
    generated = {"id", "fecha_creacion", "estado", "nivel_soporte", "asignacion"}

    assert TicketCreate is not TicketDetail
    assert set(TicketCreate.model_fields) == set(stored_ticket) - generated
    assert set(TicketDetail.model_fields) == set(stored_ticket)


@pytest.mark.parametrize(
    "field,value",
    [
        ("id", "00000000-0000-4000-8000-000000000099"),
        ("fecha_creacion", "2026-12-01T08:00:00-03:00"),
        ("estado", "cerrado"),
        ("nivel_soporte", 3),
        ("asignacion", "ingenieria-demo-01"),
    ],
)
def test_t02_r06_r07_creation_rejects_each_server_generated_field(
    stored_ticket, field, value
):
    input_fields = ("cliente", "categoria", "prioridad", "titulo", "descripcion")
    payload = {name: stored_ticket[name] for name in input_fields}
    payload[field] = value

    with pytest.raises(ValidationError) as raised:
        TicketCreate.model_validate(payload)

    errors = raised.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == (field,)
    assert errors[0]["type"] == "extra_forbidden"
    assert errors[0]["msg"]


def test_t02_r06_r07_creation_rejects_generated_fields_even_with_initial_values(
    stored_ticket,
):
    with pytest.raises(ValidationError) as raised:
        TicketCreate.model_validate(stored_ticket)

    generated = {"id", "fecha_creacion", "estado", "nivel_soporte", "asignacion"}
    errors = raised.value.errors()
    assert len(errors) == len(generated)
    assert {error["loc"] for error in errors} == {(field,) for field in generated}
    assert all(
        error["type"] == "extra_forbidden" and error["msg"] for error in errors
    )


def test_t02_creation_rejects_malformed_json():
    with pytest.raises(ValidationError) as raised:
        TicketCreate.model_validate_json('{"cliente": ')

    errors = raised.value.errors()
    assert len(errors) == 1
    assert errors[0]["type"] == "json_invalid"
    assert errors[0]["msg"]


def test_t02_r05_detail_serializes_all_supplied_fields(stored_ticket):
    detail = TicketDetail.model_validate(stored_ticket)

    assert detail.model_dump(mode="json") == stored_ticket


@pytest.mark.parametrize("empty", [False, True], ids=["with-item", "empty"])
def test_t02_list_contract_contains_items_and_total(stored_ticket, empty):
    payload = {"items": [] if empty else [stored_ticket], "total": 0 if empty else 1}

    result = TicketList.model_validate(payload)

    assert result.model_dump(mode="json") == payload


@pytest.mark.parametrize("field", ["titulo", "page_size", None])
def test_t02_common_error_contains_code_message_and_optional_field(field):
    payload = {"code": "validation_error", "message": "Solicitud inválida.", "field": field}

    error = ErrorResponse.model_validate(payload)

    assert error.model_dump(mode="json") == payload


def test_t02_common_error_can_omit_field_for_non_field_errors():
    error = ErrorResponse.model_validate({"code": "not_found", "message": "Ticket inexistente."})

    assert error.model_dump(mode="json") == {
        "code": "not_found", "message": "Ticket inexistente.", "field": None,
    }


@pytest.mark.parametrize("missing", ["code", "message"])
def test_t02_common_error_requires_code_and_message(missing):
    payload = {"code": "validation_error", "message": "Solicitud inválida."}
    del payload[missing]

    with pytest.raises(ValidationError) as raised:
        ErrorResponse.model_validate(payload)

    assert any(
        error["loc"] == (missing,) and error["type"] == "missing"
        for error in raised.value.errors()
    )
