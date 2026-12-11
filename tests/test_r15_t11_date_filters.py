"""T11/R15: extremos inclusivos, conversión de zona y precisión de minuto."""

from datetime import datetime, timedelta

import pytest
from sqlalchemy import text

from t04_support import ROLES
from t06_support import creation_api, headers, payload
from t09_support import assert_page
from t11_support import date_filter_api


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("params,numbers", [
    ({"desde": "2026-12-04T10:30-03:00", "hasta": "2026-12-04T11:00-03:00"},
     [5, 4, 2, 3]),
    ({"desde": "2026-12-04T10:30-03:00"}, [10, 9, 6, 5, 4, 2, 3]),
    ({"hasta": "2026-12-04T11:00-03:00"}, [5, 4, 2, 3, 1, 8, 7]),
    ({"desde": "2026-12-04T10:30-03:00", "hasta": "2026-12-04T10:30-03:00"},
     [2, 3]),
    ({"desde": "2026-12-03T23:59-03:00", "hasta": "2026-12-04T00:00-03:00"},
     [8, 7]),
    ({"desde": "2026-12-05T00:00-03:00"}, [10, 9]),
    ({"hasta": "2026-12-03T23:59-03:00"}, [7]),
])
def test_r04_r15_inclusive_range_and_independent_bounds_for_every_role(
    date_filter_api, role, params, numbers,
):
    api, tickets = date_filter_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params=params, headers=headers(api.records[role]))
    assert_page(response, [tickets[number] for number in numbers])
    assert statements, "El filtro debe consultar persistencia real"
    assert not any(sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                   for sql in statements)
    assert api.snapshot() == before


@pytest.mark.parametrize("params", [
    {"desde": "2026-12-04T13:30Z", "hasta": "2026-12-04T14:00Z"},
    {"desde": "2026-12-04T22:30+09:00", "hasta": "2026-12-04T23:00+09:00"},
    {"desde": "2026-12-04T10:30:59.999999-03:00",
     "hasta": "2026-12-04T11:00:00.000001-03:00"},
    {"desde": "2026-12-04T13:30:59.999999Z", "hasta": "2026-12-04T23:00:59+09:00"},
])
def test_r15_equivalent_zones_and_seconds_select_the_same_argentine_minutes(
    date_filter_api, params,
):
    api, tickets = date_filter_api
    before = api.snapshot()
    with api.client() as client:
        response = client.get("/tickets", params=params,
                              headers=headers(api.records["operaciones"]))
    assert_page(response, [tickets[number] for number in [5, 4, 2, 3]])
    assert api.snapshot() == before


def test_r15_inverted_seconds_in_the_same_normalized_minute_form_a_valid_range(date_filter_api):
    api, tickets = date_filter_api
    with api.client() as client:
        response = client.get("/tickets", params={
            "desde": "2026-12-04T13:30:59.999999Z",
            "hasta": "2026-12-04T10:30:00-03:00",
        }, headers=headers(api.records["ingeniería"]))
    assert_page(response, [tickets[2], tickets[3]])


@pytest.mark.parametrize("role", ROLES)
def test_r15_omitting_both_dates_preserves_unrestricted_listing(date_filter_api, role):
    api, tickets = date_filter_api
    with api.client() as client:
        response = client.get("/tickets", headers=headers(api.records[role]))
    assert_page(response, [tickets[number] for number in [10, 9, 6, 5, 4, 2, 3, 1, 8, 7]])


@pytest.mark.parametrize("page", [1, 2, 3, 10**20])
def test_r15_r18_r21_r25_date_filter_keeps_order_total_and_pagination(date_filter_api, page):
    api, tickets = date_filter_api
    with api.client() as client:
        response = client.get("/tickets", params={
            "desde": "2026-12-04T10:30-03:00", "hasta": "2026-12-04T11:00-03:00",
            "page": page, "page_size": 3,
        }, headers=headers(api.records["ingeniería"]))
    assert_page(response, [tickets[number] for number in [5, 4, 2, 3]], page=page, page_size=3)


@pytest.mark.parametrize("params", [
    {"desde": "2026-12-06T00:00-03:00"},
    {"hasta": "2026-12-02T23:59-03:00"},
    {"desde": "2026-12-04T10:31-03:00", "hasta": "2026-12-04T10:44-03:00"},
])
def test_r15_r22_valid_date_query_without_matches_returns_zero_total(date_filter_api, params):
    api, _ = date_filter_api
    with api.client() as client:
        response = client.get("/tickets", params=params,
                              headers=headers(api.records["soporte y producto"]))
    assert_page(response, [])


def test_r06_r15_http_creation_at_local_midnight_is_found_by_equivalent_utc_minute(creation_api):
    api = creation_api
    api.clock.now = datetime.fromisoformat("2026-12-05T03:00:59.999999Z")
    with api.client() as client:
        created = client.post("/tickets", json=payload(titulo="Medianoche sintética T11"),
                              headers=headers(api.records["ingeniería"]))
        assert created.status_code == 201, created.text
        ticket = created.json()
        assert ticket["fecha_creacion"] == "2026-12-05T00:00:00-03:00"
        with api.engine.connect() as connection:
            raw = connection.execute(text(
                "SELECT fecha_creacion FROM tickets WHERE titulo = :title"
            ), {"title": "Medianoche sintética T11"}).scalar_one()
        assert datetime.fromisoformat(raw) == datetime(2026, 12, 5, 3, 0)
        before = api.snapshot()
        response = client.get("/tickets", params={
            "desde": "2026-12-05T03:00:37Z", "hasta": "2026-12-05T00:00:59-03:00",
        }, headers=headers(api.records["operaciones"]))
    assert_page(response, [ticket])
    assert api.snapshot() == before
    assert datetime.fromisoformat(ticket["fecha_creacion"]).utcoffset() == timedelta(hours=-3)
