"""T12/R22: búsquedas sin coincidencias sobre colecciones vacías y pobladas."""

import pytest

from t04_support import ROLES
from t06_support import creation_api, headers
from t09_support import assert_page
from t12_support import search_api, seed_search_tickets


@pytest.mark.parametrize("role", ROLES)
def test_r16_r22_nonmatching_search_returns_empty_items_and_zero_total(search_api, role):
    api, _ = search_api
    before = api.snapshot()
    with api.client() as client:
        response = client.get("/tickets", params={"q": "sin-coincidencia-t12"},
                              headers=headers(api.records[role]))
    assert_page(response, [])
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r22_search_on_empty_collection_returns_empty_items_and_zero_total(creation_api, role):
    api = creation_api
    seed_search_tickets(api, [])
    with api.client() as client:
        response = client.get("/tickets", params={"q": "impresora"},
                              headers=headers(api.records[role]))
    assert_page(response, [])
    assert api.snapshot() == {}
