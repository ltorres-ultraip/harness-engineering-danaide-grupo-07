"""T13/R23: un parámetro inválido invalida la consulta conjunta antes de SQL."""

import pytest

from t06_support import assert_error, creation_api, headers
from t13_support import COMBINED_QUERY


@pytest.mark.parametrize("field,value", [
    ("cliente", ""), ("categoria", "\u2003"),
    ("prioridad", "urgente"), ("prioridad", " "), ("q", "\t\n"),
    ("desde", "sin-fecha"), ("desde", "2026-12-04T10:30"),
    ("hasta", ""), ("hasta", "2026-12-04T10:29-03:00"),
    ("page", "0"), ("page", "1.5"),
    ("page_size", "0"), ("page_size", "101"), ("page_size", "muchos"),
])
def test_r23_invalid_parameter_in_combined_query_identifies_field_without_sql(
    creation_api, field, value,
):
    api = creation_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={**COMBINED_QUERY, field: value},
                              headers=headers(api.records["ingeniería"]))
    assert_error(response, 422, field=field)
    assert statements == []
    assert api.snapshot() == before


def test_r23_multiple_invalid_parameters_in_combined_query_are_all_identified(creation_api):
    api = creation_api
    invalid = {"cliente": "", "categoria": " ", "prioridad": "urgente",
               "q": "\t", "page": 0, "page_size": 101}
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={**COMBINED_QUERY, **invalid},
                              headers=headers(api.records["operaciones"]))
    errors = assert_error(response, 422)
    assert {error.field for error in errors} == set(invalid)
    assert statements == []
    assert api.snapshot() == before
