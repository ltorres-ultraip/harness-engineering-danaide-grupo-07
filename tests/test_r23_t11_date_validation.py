"""T11/R23: errores de fecha comunes, identificados y anteriores a cualquier SQL."""

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from t06_support import assert_error, creation_api, headers


@pytest.mark.parametrize("field", ["desde", "hasta"])
@pytest.mark.parametrize("value", [
    "", " ", "\t\n", "\u2003\u00a0", "fecha-invalida-t11",
    "2026-02-29T10:30-03:00", "2026-13-04T10:30-03:00",
    "2026-12-04T25:00-03:00", "2026-12-04T10:30+25:00",
    "2026-12-04T10:30:00", "2026-12-04", "1796389200",
])
def test_r23_invalid_date_bound_identifies_parameter_without_sql(creation_api, field, value):
    api = creation_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={field: value},
                              headers=headers(api.records["operaciones"]))
    assert_error(response, 422, field=field)
    assert all(set(item) == {"code", "message", "field"}
               for item in response.json()["detail"])
    assert "fecha-invalida-t11" not in response.text
    assert statements == [], "Validar fechas antes de consultar tickets o su total"
    assert api.snapshot() == before


@pytest.mark.parametrize("params", [
    {"desde": "2026-12-04T11:01-03:00", "hasta": "2026-12-04T11:00-03:00"},
    {"desde": "2026-12-05T00:00-03:00", "hasta": "2026-12-04T23:59-03:00"},
    # Las horas locales aparentan estar ordenadas; los instantes están invertidos.
    {"desde": "2026-12-04T10:30-03:00", "hasta": "2026-12-04T12:29Z"},
])
def test_r23_inverted_normalized_range_identifies_hasta_without_sql(creation_api, params):
    api = creation_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params=params,
                              headers=headers(api.records["ingeniería"]))
    assert_error(response, 422, field="hasta")
    assert statements == []
    assert api.snapshot() == before


@pytest.mark.parametrize("params,field", [
    ({"desde": ""}, "desde"),
    ({"hasta": "2026-12-04T10:30"}, "hasta"),
    ({"desde": "2026-12-04T11:00-03:00", "hasta": "2026-12-04T10:30-03:00"}, "hasta"),
])
def test_r23_empty_database_still_rejects_invalid_dates_without_sql(creation_api, params, field):
    api = creation_api
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params=params,
                              headers=headers(api.records["soporte y producto"]))
    assert_error(response, 422, field=field)
    assert statements == []
    assert api.snapshot() == {}


def test_r23_both_invalid_bounds_report_both_parameters_without_sql(creation_api):
    api = creation_api
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={"desde": "", "hasta": "fecha-invalida-t11"},
                              headers=headers(api.records["ingeniería"]))
    errors = assert_error(response, 422)
    assert {error.field for error in errors} == {"desde", "hasta"}
    assert "fecha-invalida-t11" not in response.text
    assert statements == []
