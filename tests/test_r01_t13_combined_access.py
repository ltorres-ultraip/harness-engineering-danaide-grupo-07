"""T13/R1: las consultas conjuntas autentican antes de validar o consultar SQL."""

import pytest

from t04_support import EXPIRES_AT, configure
from t06_support import assert_error, creation_api, headers
from t13_support import COMBINED_QUERY


@pytest.mark.parametrize("credential", ["absent", "invalid", "expired", "revoked"])
@pytest.mark.parametrize("invalid_query", [False, True])
def test_r01_combined_query_rejects_credentials_before_validation_and_storage(
    creation_api, monkeypatch, credential, invalid_query,
):
    api = creation_api
    record = api.records["ingeniería"]
    auth_headers = headers(record)
    unknown = "desconocido-sintetico-t13"
    if credential == "absent":
        auth_headers = {}
    elif credential == "invalid":
        auth_headers = {"Authorization": f"Bearer {unknown}"}
    elif credential == "expired":
        api.clock.now = EXPIRES_AT
    else:
        with api.client() as initial:
            assert initial.get("/tickets", params=COMBINED_QUERY,
                               headers=auth_headers).status_code == 200
        configure(monkeypatch, [other for other in api.records.values() if other is not record])
    params = dict(COMBINED_QUERY)
    if invalid_query:
        params.update(q="", desde="sin-fecha", page=0, page_size=101)
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params=params, headers=auth_headers)
    assert_error(response, 401)
    assert response.headers.get("WWW-Authenticate") == "Bearer"
    assert unknown not in response.text and record["token"] not in response.text
    assert "items" not in response.json() and "total" not in response.json()
    assert all(ticket["titulo"] not in response.text and ticket["descripcion"] not in response.text
               for ticket in before.values())
    assert statements == []
    assert api.snapshot() == before
