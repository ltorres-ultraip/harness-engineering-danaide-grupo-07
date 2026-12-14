"""T13/R13/R18–R22/R25: paginar el conjunto filtrado, conservando su total."""

import pytest

from t04_support import ROLES
from t06_support import creation_api, headers
from t09_support import assert_page
from t13_support import COMBINED_QUERY, combined_pagination_api


@pytest.mark.parametrize("pagination,page,page_size", [
    ({}, 1, 20),
    ({"page": 2}, 2, 20),
    ({"page_size": 1}, 1, 1),
    ({"page_size": 100}, 1, 100),
    ({"page": 3, "page_size": 20}, 3, 20),
    ({"page": 45, "page_size": 1}, 45, 1),
    ({"page": 2, "page_size": 37}, 2, 37),
])
def test_r13_r18_r19_r20_r21_filtered_page_uses_full_filtered_total_and_defaults(
    combined_pagination_api, pagination, page, page_size,
):
    api, expected = combined_pagination_api
    before = api.snapshot()
    assert len(before) == 125 and len(expected) == 45
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={**COMBINED_QUERY, **pagination},
                              headers=headers(api.records["ingeniería"]))
    assert_page(response, expected, page=page, page_size=page_size)
    assert statements
    assert not any(sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                   for sql in statements)
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r04_r17_r18_r21_navigation_keeps_filtered_ties_without_duplicates_or_omissions(
    combined_pagination_api, role,
):
    api, expected = combined_pagination_api
    before = api.snapshot()
    observed = []
    with api.client() as client:
        for page in range(1, 4):
            response = client.get("/tickets", params={**COMBINED_QUERY, "page": page},
                                  headers=headers(api.records[role]))
            body = assert_page(response, expected, page=page)
            observed.extend(item["id"] for item in body["items"])
    # Reconstruir aplicación/sesión no cambia la segunda página del conjunto fijo.
    with api.client() as restarted:
        response = restarted.get("/tickets", params={**COMBINED_QUERY, "page": 2},
                                 headers=headers(api.records[role]))
        assert_page(response, expected, page=2)
    assert observed == [item["id"] for item in expected]
    assert len(observed) == len(set(observed)) == 45
    assert api.snapshot() == before


@pytest.mark.parametrize("page,page_size", [(4, 20), (46, 1), (2, 100), (10**20, 100)])
def test_r21_r25_page_after_filtered_last_preserves_nonzero_filtered_total(
    combined_pagination_api, page, page_size,
):
    api, expected = combined_pagination_api
    before = api.snapshot()
    with api.client() as client:
        response = client.get("/tickets", params={
            **COMBINED_QUERY, "page": page, "page_size": page_size,
        }, headers=headers(api.records["operaciones"]))
    body = assert_page(response, expected, page=page, page_size=page_size)
    assert body == {"items": [], "total": 45}
    assert api.snapshot() == before
