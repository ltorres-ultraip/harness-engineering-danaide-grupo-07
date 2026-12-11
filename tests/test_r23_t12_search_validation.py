"""T12/R23: q vacío o de solo blancos se rechaza antes de consultar SQL."""

import pytest

from t06_support import assert_error, creation_api, headers
from t12_support import seed_search_tickets


@pytest.mark.parametrize("query", ["", "   ", "\t\n", "\u00a0", "\u2003"])
@pytest.mark.parametrize("empty", [False, True])
def test_r23_empty_or_whitespace_search_identifies_q_without_querying_storage(
    creation_api, query, empty,
):
    api = creation_api
    if empty:
        seed_search_tickets(api, [])
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={"q": query},
                              headers=headers(api.records["ingeniería"]))
    errors = assert_error(response, 422, field="q")
    assert all(error.field == "q" for error in errors)
    assert all(set(error) == {"code", "message", "field"}
               for error in response.json()["detail"])
    assert statements == []
    assert api.snapshot() == before
