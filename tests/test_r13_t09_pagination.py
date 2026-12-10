"""T09/R13/R18–R21: defaults, tamaños y navegación del listado real."""

import pytest

from t04_support import ROLES
from t06_support import creation_api, headers
from t09_support import assert_page, pagination_api


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("params,page,page_size", [
    ({}, 1, 20),
    ({"page": "1", "page_size": "20"}, 1, 20),
    ({"page": "1"}, 1, 20),
    ({"page": "2"}, 2, 20),
    ({"page_size": "1"}, 1, 1),
    ({"page_size": "100"}, 1, 100),
])
def test_r04_r13_r19_r21_pagination_defaults_apply_to_each_omitted_parameter(
    pagination_api, role, params, page, page_size,
):
    api, expected = pagination_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params=params, headers=headers(api.records[role]))

    assert_page(response, expected, page=page, page_size=page_size)
    assert statements, "La página debe leer la persistencia real"
    assert not any(sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                   for sql in statements)
    assert api.snapshot() == before


@pytest.mark.parametrize("page_size,page", [(1, 1), (1, 125), (100, 1), (100, 2), (37, 2)])
def test_r20_r21_valid_page_sizes_and_partial_last_page_preserve_full_total(
    pagination_api, page_size, page,
):
    api, expected = pagination_api
    before = api.snapshot()
    with api.client() as client:
        response = client.get(
            "/tickets", params={"page": page, "page_size": page_size},
            headers=headers(api.records["ingeniería"]),
        )

    assert_page(response, expected, page=page, page_size=page_size)
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r13_r18_r21_navigation_keeps_ties_ordered_without_duplicates_or_omissions(
    pagination_api, role,
):
    api, expected = pagination_api
    before = api.snapshot()
    observed = []
    with api.client() as client:
        for page in range(1, 8):
            response = client.get(
                "/tickets", params={"page": page, "page_size": 20},
                headers=headers(api.records[role]),
            )
            body = assert_page(response, expected, page=page)
            observed.extend(item["id"] for item in body["items"])
        # Volver a una página sobre el conjunto fijo debe conservar el resultado.
        repeated = client.get("/tickets", params={"page": 2, "page_size": 20},
                              headers=headers(api.records[role]))
        assert_page(repeated, expected, page=2)

    assert observed == [item["id"] for item in expected]
    assert len(observed) == len(set(observed)) == 125
    assert api.snapshot() == before
