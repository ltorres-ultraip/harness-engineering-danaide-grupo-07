"""T10/R23: filtros vacíos y prioridades inválidas se rechazan antes de SQL."""

import pytest

from t06_support import assert_error, creation_api, headers
from t10_support import seed_tickets


@pytest.mark.parametrize("field", ["cliente", "categoria", "prioridad"])
@pytest.mark.parametrize("value", ["", " ", "\t\n", "\u2003\u00a0"])
def test_r23_present_empty_or_whitespace_filter_identifies_parameter_without_sql(
    creation_api, field, value,
):
    api = creation_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={field: value},
                              headers=headers(api.records["ingeniería"]))
    assert_error(response, 422, field=field)
    assert statements == [], "Validar los filtros antes de consultar tickets o total"
    assert api.snapshot() == before


@pytest.mark.parametrize("value", ["urgente", "CRÍTICA", "critica", "P1", "alta ", "null", "1"])
def test_r23_invalid_priority_lists_allowed_values_without_echoing_input(creation_api, value):
    api = creation_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={"prioridad": value},
                              headers=headers(api.records["operaciones"]))
    errors = assert_error(response, 422, field="prioridad")
    message = " ".join(error.message for error in errors)
    assert all(priority in message for priority in ("crítica", "alta", "media", "baja"))
    assert value not in message
    assert all(set(item) == {"code", "message", "field"}
               for item in response.json()["detail"])
    assert statements == []
    assert api.snapshot() == before


@pytest.mark.parametrize("field,value", [
    ("cliente", ""), ("categoria", " "), ("prioridad", "urgente"),
])
def test_r23_empty_database_still_rejects_invalid_filter(creation_api, field, value):
    api = creation_api
    seed_tickets(api, [])
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={field: value},
                              headers=headers(api.records["ingeniería"]))
    assert_error(response, 422, field=field)
    assert statements == []
    assert api.snapshot() == {}
