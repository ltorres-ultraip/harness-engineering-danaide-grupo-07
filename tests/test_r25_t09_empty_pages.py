"""T09/R21/R22/R25: distinguir una página posterior de una colección vacía."""

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from t06_support import creation_api, headers
from t09_support import assert_page, pagination_api


@pytest.mark.parametrize("page,page_size", [(8, 20), (3, 100), (126, 1), (10**20, 100)])
def test_r21_r25_page_after_last_returns_empty_items_and_preserves_nonzero_total(
    pagination_api, page, page_size,
):
    api, expected = pagination_api
    before = api.snapshot()
    with api.client() as client:
        response = client.get(
            "/tickets", params={"page": page, "page_size": page_size},
            headers=headers(api.records["operaciones"]),
        )

    body = assert_page(response, expected, page=page, page_size=page_size)
    assert body == {"items": [], "total": 125}
    assert api.snapshot() == before


@pytest.mark.parametrize("page,page_size", [(1, 20), (2, 1), (10**20, 100)])
def test_r22_empty_collection_has_zero_total_on_any_valid_page(creation_api, page, page_size):
    api = creation_api
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
    assert api.snapshot() == {}
    with api.client() as client:
        response = client.get(
            "/tickets", params={"page": page, "page_size": page_size},
            headers=headers(api.records["soporte y producto"]),
        )

    assert_page(response, [], page=page, page_size=page_size)
    assert response.json() == {"items": [], "total": 0}
    assert api.snapshot() == {}
