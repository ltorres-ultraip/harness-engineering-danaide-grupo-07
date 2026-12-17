"""T06: acceso real a POST /tickets, sin SQL ni efectos al denegar."""

from datetime import timedelta

import pytest

from t04_support import EXPIRES_AT, ISSUED_AT, ROLES, configure, identity_record
from t06_support import assert_created, assert_error, creation_api, headers, payload


@pytest.mark.parametrize("invalid_body", [False, True], ids=["valid-body", "invalid-body"])
@pytest.mark.parametrize("credential,status", [("absent", 401), ("invalid", 401),
                                              ("operations", 403)])
def test_r01_r02_http_denial_precedes_storage_even_with_invalid_input(
    creation_api, credential, status, invalid_body,
):
    api = creation_api
    auth_headers = {
        "absent": {}, "invalid": {"Authorization": "Bearer desconocido-sintetico-t06"},
        "operations": headers(api.records["operaciones"]),
    }[credential]
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.post("/tickets", json={} if invalid_body else payload(),
                               headers=auth_headers)
    assert_error(response, status)
    assert statements == [], "El rechazo debe ocurrir antes de acceder a tickets"
    assert api.snapshot() == before


@pytest.mark.parametrize("offset,status", [(-1, 201), (0, 401), (1, 401)],
                         ids=["before-expiry", "at-expiry", "after-expiry"])
def test_r01_r26_http_expiration_preserves_exact_credential_boundary(creation_api, offset, status):
    api = creation_api
    api.clock.now = EXPIRES_AT + timedelta(microseconds=offset)
    before = api.snapshot()
    sent = payload()
    with api.client() as client, api.capture_sql() as statements:
        response = client.post("/tickets", json=sent,
                               headers=headers(api.records["soporte y producto"]))
    if status == 201:
        assert_created(api, response, sent, before)
    else:
        assert_error(response, status)
        assert statements == []
        assert api.snapshot() == before


def test_r01_r28_http_revocation_rejects_removed_token_after_instances_restart(
    creation_api, monkeypatch,
):
    api = creation_api
    revoked = api.records["ingeniería"]
    with api.client() as client:
        before = api.snapshot()
        sent = payload()
        assert_created(api, client.post("/tickets", json=sent, headers=headers(revoked)),
                       sent, before)
    configure(monkeypatch, [api.records["soporte y producto"], api.records["operaciones"]])
    before = api.snapshot()
    for _ in range(2):
        with api.client() as restarted, api.capture_sql() as statements:
            response = restarted.post("/tickets", json=payload(), headers=headers(revoked))
        assert_error(response, 401)
        assert statements == []
        assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r02_r03_r26_r29_http_replacement_uses_configured_role_and_own_lifetime(
    creation_api, monkeypatch, role,
):
    api = creation_api
    old = api.records[role]
    issued = ISSUED_AT + timedelta(hours=12)
    replacement = identity_record(old["identity"], role, issued_at=issued,
                                  expires_at=issued + timedelta(hours=24))
    configure(monkeypatch, [replacement])
    api.clock.now = EXPIRES_AT  # El reemplazo sigue vigente tras vencer el anterior.
    before = api.snapshot()
    with api.client() as client:
        with api.capture_sql() as statements:
            assert_error(client.post("/tickets", json=payload(), headers=headers(old)), 401)
        assert statements == []
        assert api.snapshot() == before
        sent = payload()
        with api.capture_sql() as statements:
            response = client.post("/tickets?role=ingenieria", json=sent,
                                   headers={**headers(replacement), "X-Role": "ingenieria"})
        if role == "operaciones":
            assert_error(response, 403)
            assert statements == []
            assert api.snapshot() == before
        else:
            assert_created(api, response, sent, before)
        before_expired = api.snapshot()
        api.clock.now = issued + timedelta(hours=24)
        with api.capture_sql() as statements:
            response = client.post("/tickets", json=sent, headers=headers(replacement))
        assert_error(response, 401)
        assert statements == []
        assert api.snapshot() == before_expired
