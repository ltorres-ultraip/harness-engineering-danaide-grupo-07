"""T09/R23: errores de paginación antes de consultar tickets."""

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from t06_support import assert_error, creation_api, headers


@pytest.mark.parametrize("field,value", [
    ("page", "0"), ("page", "-1"), ("page", "1.5"),
    ("page", "abc"), ("page", ""), ("page", "true"),
    ("page_size", "0"), ("page_size", "-1"), ("page_size", "101"),
    ("page_size", "1.5"), ("page_size", "abc"), ("page_size", ""),
    ("page_size", "true"),
])
def test_r23_invalid_pagination_identifies_parameter_without_reading_tickets(
    creation_api, field, value,
):
    api = creation_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get(
            "/tickets", params={field: value}, headers=headers(api.records["ingeniería"]),
        )

    assert_error(response, 422, field=field)
    assert statements == [], "Validar parámetros antes de leer tickets o total"
    assert api.snapshot() == before


def test_r23_both_invalid_pagination_parameters_are_identified(creation_api):
    api = creation_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get(
            "/tickets", params={"page": 0, "page_size": 101},
            headers=headers(api.records["operaciones"]),
        )

    errors = assert_error(response, 422)
    assert {error.field for error in errors} == {"page", "page_size"}
    assert statements == []
    assert api.snapshot() == before


@pytest.mark.parametrize("field,value", [("page", 0), ("page_size", 101)])
def test_r23_empty_collection_does_not_skip_pagination_validation(creation_api, field, value):
    api = creation_api
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
    assert api.snapshot() == {}
    with api.client() as client, api.capture_sql() as statements:
        response = client.get(
            "/tickets", params={field: value}, headers=headers(api.records["ingeniería"]),
        )

    assert_error(response, 422, field=field)
    assert statements == []
    assert api.snapshot() == {}
