"""T07/R1: autenticar antes de validar el ID o acceder a tickets."""

from datetime import timedelta
from uuid import UUID

import pytest

from t04_support import EXPIRES_AT, ROLES, configure
from t06_support import assert_detail_fields, assert_error, creation_api, headers


def ticket_path(api, kind):
    if kind == "existing":
        return f"/tickets/{next(iter(api.snapshot()))}"
    if kind == "missing":
        return f"/tickets/{UUID(int=0)}"
    return "/tickets/no-es-uuid"


def assert_no_disclosure(response, snapshot, record):
    assert record["token"] not in response.text
    for ticket in snapshot.values():
        assert ticket["descripcion"] not in response.text
        assert ticket["titulo"] not in response.text


@pytest.mark.parametrize("kind", ["existing", "missing", "invalid"])
@pytest.mark.parametrize("credential", ["absent", "invalid", "expired"])
def test_r01_detail_denies_invalid_auth_before_id_validation_or_storage(
    creation_api, kind, credential,
):
    api = creation_api
    record = api.records["ingeniería"]
    auth_headers = {
        "absent": {},
        "invalid": {"Authorization": "Bearer desconocido-sintetico-t07"},
        "expired": headers(record),
    }[credential]
    if credential == "expired":
        api.clock.now = EXPIRES_AT
    path = ticket_path(api, kind)
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get(path, headers=auth_headers)

    assert_error(response, 401)
    assert response.headers.get("WWW-Authenticate") == "Bearer"
    assert_no_disclosure(response, before, record)
    assert "desconocido-sintetico-t07" not in response.text
    assert statements == [], "La autenticación debe preceder al acceso a tickets"
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("offset,status", [(-1, 200), (0, 401), (1, 401)],
                         ids=["before-expiry", "at-expiry", "after-expiry"])
def test_r01_r26_detail_respects_exact_expiration_boundary(creation_api, role, offset, status):
    api = creation_api
    api.clock.now = EXPIRES_AT + timedelta(microseconds=offset)
    before = api.snapshot()
    ticket_id = next(iter(before))
    record = api.records[role]
    with api.client() as client, api.capture_sql() as statements:
        response = client.get(f"/tickets/{ticket_id}", headers=headers(record))

    if status == 200:
        assert response.status_code == 200, response.text
        assert_detail_fields(response.json(), before[ticket_id])
        assert statements
    else:
        assert_error(response, 401)
        assert_no_disclosure(response, before, record)
        assert statements == []
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("kind", ["existing", "missing", "invalid"])
def test_r01_r28_detail_rejects_revoked_token_after_instances_restart(
    creation_api, monkeypatch, role, kind,
):
    api = creation_api
    record = api.records[role]
    path = ticket_path(api, kind)
    before = api.snapshot()
    # Cargar primero una instancia con el token presente; luego retirarlo
    # y reconstruir las dos instancias para verificar la revocación configurada.
    with api.client() as initial:
        assert initial.get("/openapi.json").status_code == 200
    configure(monkeypatch, [other for other in api.records.values() if other is not record])
    for _ in range(2):
        with api.client() as restarted, api.capture_sql() as statements:
            response = restarted.get(path, headers=headers(record))
        assert_error(response, 401)
        assert_no_disclosure(response, before, record)
        assert statements == []
        assert api.snapshot() == before
