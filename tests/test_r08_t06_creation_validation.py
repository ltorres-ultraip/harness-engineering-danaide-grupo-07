"""T06: validación HTTP con errores comunes y conservación de la base."""

import pytest

from t06_support import assert_error, creation_api, headers, payload


FIELDS = ("cliente", "categoria", "prioridad", "titulo", "descripcion")
LIMITS = [("cliente", 255), ("categoria", 255), ("titulo", 200), ("descripcion", 32_767)]


def reject(api, sent, *, field):
    before = api.snapshot()
    with api.client() as client:
        response = client.post("/tickets", json=sent,
                               headers=headers(api.records["ingeniería"]))
    errors = assert_error(response, 422, field=field)
    assert api.snapshot() == before
    # D2/D9: los errores no copian el contenido recibido.
    assert sent.get("descripcion", "MARCADOR-AUSENTE-T06") not in response.text
    return errors


@pytest.mark.parametrize("field", FIELDS)
def test_r08_http_missing_required_field_is_identified_without_inserting(creation_api, field):
    sent = payload()
    del sent[field]
    reject(creation_api, sent, field=field)


@pytest.mark.parametrize("field", FIELDS)
@pytest.mark.parametrize("value", [None, "", "   ", "\t\n", "\u00a0\u2003", 123, 1.5, True, [], {}],
                         ids=["null", "empty", "spaces", "tabs-newline", "unicode-whitespace",
                              "integer", "float", "boolean", "array", "object"])
def test_r08_http_empty_null_or_wrong_type_does_not_insert(creation_api, field, value):
    sent = payload(**{field: value})
    before = creation_api.snapshot()
    with creation_api.client() as client:
        response = client.post("/tickets", json=sent,
                               headers=headers(creation_api.records["ingeniería"]))
    assert_error(response, 422, field=field)
    assert creation_api.snapshot() == before


@pytest.mark.parametrize("field,limit", LIMITS)
@pytest.mark.parametrize("character", ["a", "ñ", "💧"], ids=["ascii", "accent", "emoji"])
def test_r09_http_maximum_plus_one_identifies_field_and_limit_without_inserting(
    creation_api, field, limit, character,
):
    sent = payload(**{field: character * (limit + 1)})
    errors = reject(creation_api, sent, field=field)
    assert any(error.field == field and str(limit) in error.message for error in errors)


def test_r09_http_counts_surrounding_spaces_without_trimming_to_fit(creation_api):
    errors = reject(creation_api, payload(titulo=" " + "a" * 199 + " "), field="titulo")
    assert any(error.field == "titulo" and "200" in error.message for error in errors)


@pytest.mark.parametrize("priority", ["urgente", "P1", "critica", "ALTA", " alta "])
def test_r10_http_invalid_priority_lists_allowed_values_without_inserting(creation_api, priority):
    errors = reject(creation_api, payload(prioridad=priority), field="prioridad")
    message = " ".join(error.message for error in errors if error.field == "prioridad")
    assert all(value in message for value in ["crítica", "alta", "media", "baja"])


@pytest.mark.parametrize("field,value", [
    ("id", "00000000-0000-4000-8000-000000000099"),
    ("fecha_creacion", "2026-12-01T08:00:00-03:00"),
    ("estado", "abierto"), ("nivel_soporte", 1), ("asignacion", None),
    ("role", "ingeniería"),
])
def test_r06_r07_http_client_generated_or_extra_fields_are_rejected(creation_api, field, value):
    reject(creation_api, payload(**{field: value}), field=field)


def test_r08_http_all_missing_fields_have_common_errors_without_inserting(creation_api):
    errors = reject(creation_api, {}, field="cliente")
    assert {error.field for error in errors} == set(FIELDS)


def test_r08_http_malformed_json_returns_clear_error_without_inserting(creation_api):
    api = creation_api
    before = api.snapshot()
    with api.client() as client:
        response = client.post("/tickets", content='{"cliente": ',
                               headers={**headers(api.records["ingeniería"]),
                                        "Content-Type": "application/json"})
    assert_error(response, 422)
    assert api.snapshot() == before
