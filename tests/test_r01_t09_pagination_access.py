"""T09/R1: la paginación no debe adelantar validación ni SQL a autenticación."""

import pytest

from t04_support import EXPIRES_AT, configure
from t06_support import assert_error, creation_api, headers


@pytest.mark.parametrize("credential", ["absent", "invalid", "expired", "revoked"])
@pytest.mark.parametrize("params", [
    {"page": 2, "page_size": 20},
    {"page": 0},
    {"page_size": 101},
    {"page": "no-es-entero", "page_size": 0},
])
def test_r01_pagination_authentication_precedes_query_validation_and_storage(
    creation_api, monkeypatch, credential, params,
):
    api = creation_api
    record = api.records["ingeniería"]
    unknown = "desconocido-sintetico-t09"
    auth_headers = headers(record)
    if credential == "absent":
        auth_headers = {}
    elif credential == "invalid":
        auth_headers = {"Authorization": f"Bearer {unknown}"}
    elif credential == "expired":
        api.clock.now = EXPIRES_AT
    else:
        with api.client() as initial:
            assert initial.get("/openapi.json").status_code == 200
        configure(monkeypatch, [other for other in api.records.values() if other is not record])
    before = api.snapshot()

    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params=params, headers=auth_headers)

    assert_error(response, 401)
    assert response.headers.get("WWW-Authenticate") == "Bearer"
    assert record["token"] not in response.text
    assert unknown not in response.text
    for ticket in before.values():
        assert ticket["titulo"] not in response.text
        assert ticket["descripcion"] not in response.text
    assert statements == [], "Autenticar antes de validar o consultar la página"
    assert api.snapshot() == before
