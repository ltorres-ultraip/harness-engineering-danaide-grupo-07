"""T08/R1: autenticación real antes de leer la colección de tickets."""

from datetime import timedelta

import pytest

from t04_support import EXPIRES_AT, ROLES, configure
from t06_support import assert_error, creation_api, headers


def assert_denied_without_storage(api, response, statements, before, *tokens):
    assert_error(response, 401)
    assert response.headers.get("WWW-Authenticate") == "Bearer"
    for token in tokens:
        assert token not in response.text
    for ticket in before.values():
        assert ticket["titulo"] not in response.text
        assert ticket["descripcion"] not in response.text
    assert statements == [], "Autenticar antes de acceder a tickets, incluso al conteo"
    assert api.snapshot() == before


@pytest.mark.parametrize("credential", ["absent", "invalid", "malformed"])
def test_r01_list_rejects_missing_invalid_or_malformed_credentials(creation_api, credential):
    api = creation_api
    token = "desconocido-sintetico-t08"
    auth_headers = {
        "absent": {},
        "invalid": {"Authorization": f"Bearer {token}"},
        "malformed": {"Authorization": f"Basic {token}"},
    }[credential]
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", headers=auth_headers)

    assert_denied_without_storage(api, response, statements, before, token)


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("offset,status", [(-1, 200), (0, 401), (1, 401)],
                         ids=["before-expiry", "at-expiry", "after-expiry"])
def test_r01_r26_list_respects_exact_expiration_boundary(creation_api, role, offset, status):
    api = creation_api
    api.clock.now = EXPIRES_AT + timedelta(microseconds=offset)
    record = api.records[role]
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", headers=headers(record))

    if status == 200:
        assert response.status_code == 200, response.text
        assert response.json() == {"items": list(before.values()), "total": len(before)}
        assert statements
        assert api.snapshot() == before
    else:
        assert_denied_without_storage(api, response, statements, before, record["token"])


@pytest.mark.parametrize("role", ROLES)
def test_r01_r28_list_rejects_revoked_token_after_instances_restart(
    creation_api, monkeypatch, role,
):
    api = creation_api
    record = api.records[role]
    before = api.snapshot()
    with api.client() as initial:
        assert initial.get("/openapi.json").status_code == 200
    configure(monkeypatch, [other for other in api.records.values() if other is not record])

    for _ in range(2):
        with api.client() as restarted, api.capture_sql() as statements:
            response = restarted.get("/tickets", headers=headers(record))
        assert_denied_without_storage(api, response, statements, before, record["token"])
