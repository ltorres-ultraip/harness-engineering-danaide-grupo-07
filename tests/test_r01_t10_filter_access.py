"""T10/R1: autenticar antes de validar filtros o consultar datos."""

import pytest

from t04_support import EXPIRES_AT, configure
from t06_support import assert_error, creation_api, headers


@pytest.mark.parametrize("credential", ["absent", "invalid", "expired", "revoked"])
@pytest.mark.parametrize("params", [
    {"cliente": "DEMO"},
    {"categoria": "RED"},
    {"prioridad": "alta"},
    {"cliente": ""},
    {"categoria": " "},
    {"prioridad": "urgente"},
])
def test_r01_filter_authentication_precedes_validation_and_storage(
    creation_api, monkeypatch, credential, params,
):
    api = creation_api
    record = api.records["ingeniería"]
    unknown = "desconocido-sintetico-t10"
    auth_headers = headers(record)
    if credential == "absent":
        auth_headers = {}
    elif credential == "invalid":
        auth_headers = {"Authorization": f"Bearer {unknown}"}
    elif credential == "expired":
        api.clock.now = EXPIRES_AT
    else:
        with api.client() as initial:
            assert initial.get("/tickets", headers=auth_headers).status_code == 200
        configure(monkeypatch, [other for other in api.records.values() if other is not record])
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params=params, headers=auth_headers)
    assert_error(response, 401)
    assert response.headers.get("WWW-Authenticate") == "Bearer"
    assert record["token"] not in response.text
    assert unknown not in response.text
    assert all(ticket["titulo"] not in response.text and ticket["descripcion"] not in response.text
               for ticket in before.values())
    assert statements == []
    assert api.snapshot() == before
