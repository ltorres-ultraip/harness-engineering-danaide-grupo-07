"""T05: conexión FastAPI, autenticación real de T04 y permisos tras reemplazo."""

from datetime import timedelta

from fastapi import HTTPException
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import event

from app.schemas import ErrorResponse
from t04_support import (
    ISSUED_AT, ROLES, ControlledClock, assert_identity, assert_unauthorized,
    bearer, configure, identity_record, load_auth,
)
from t05_support import permission_dependency, probe_application


@pytest.mark.parametrize(
    "role,operation",
    [("soporte y producto", "create"), ("ingeniería", "create")]
    + [(role, "read") for role in ROLES],
)
def test_t05_r03_r04_dependency_reads_bearer_and_allows_storage_after_permission(
    monkeypatch, db_session, role, operation,
):
    record, permission = permission_dependency(monkeypatch, role, operation)
    engine = db_session.get_bind()
    statements = []

    def capture_sql(*args):
        statements.append(args[2])

    event.listen(engine, "before_cursor_execute", capture_sql)
    try:
        with TestClient(probe_application(permission, engine)) as client:
            response = client.post("/probe", headers={"Authorization": bearer(record)})
    finally:
        event.remove(engine, "before_cursor_execute", capture_sql)

    assert response.status_code == 200
    assert response.json() == {"identity": record["identity"], "role": role}
    assert statements == ["SELECT 1"]


@pytest.mark.parametrize("operation", ["create", "read"])
@pytest.mark.parametrize("authorization", [None, "Bearer token-sintetico-desconocido"])
def test_t05_r01_permission_dependency_requires_authentication(
    monkeypatch, operation, authorization,
):
    _, permission = permission_dependency(monkeypatch, "ingeniería", operation)

    with pytest.raises(HTTPException) as raised:
        permission(authorization=authorization)

    assert raised.value.status_code == 401
    detail = ErrorResponse.model_validate(raised.value.detail)
    assert detail.code.strip()
    assert detail.message.strip()


@pytest.mark.parametrize("role", ROLES)
def test_t05_r29_replacement_uses_configured_role_for_permissions(monkeypatch, role):
    old = identity_record("usuario-demo-t05", role)
    configure(monkeypatch, [old])
    clock = ControlledClock(ISSUED_AT + timedelta(hours=1))
    original = load_auth(clock)
    replacement = identity_record(
        old["identity"], role, issued_at=clock.now,
        expires_at=clock.now + timedelta(hours=24),
    )
    configure(monkeypatch, [replacement])
    restarted = load_auth(clock)
    assert_unauthorized(original, bearer(replacement))
    assert_unauthorized(restarted, bearer(old))

    from app.authorization import require_permission

    read = require_permission(restarted, "read")
    assert_identity(read(authorization=bearer(replacement)), replacement)
    create = require_permission(restarted, "create")
    if role == "operaciones":
        with pytest.raises(HTTPException) as raised:
            create(authorization=bearer(replacement))
        assert raised.value.status_code == 403
        detail = ErrorResponse.model_validate(raised.value.detail)
        assert detail.code.strip()
        assert "permiso" in detail.message.casefold()
    else:
        assert_identity(create(authorization=bearer(replacement)), replacement)
