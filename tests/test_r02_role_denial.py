"""T05: operaciones no puede crear; la integración de tickets queda para T06."""

from fastapi import HTTPException
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import event

from app.schemas import ErrorResponse
from t04_support import bearer
from t05_support import permission_dependency, probe_application


def assert_permission_error(detail):
    error = ErrorResponse.model_validate(detail)
    assert error.code.strip()
    assert "permiso" in error.message.casefold()
    assert error.field is None


def test_r02_operations_cannot_create_with_a_valid_token(monkeypatch):
    record, permission = permission_dependency(monkeypatch, "operaciones", "create")

    with pytest.raises(HTTPException) as raised:
        permission(authorization=bearer(record))

    assert raised.value.status_code == 403
    assert_permission_error(raised.value.detail)
    assert record["token"] not in str(raised.value.detail)


def test_r02_r29_denial_precedes_storage_and_ignores_client_selected_role(
    monkeypatch, db_session,
):
    record, permission = permission_dependency(monkeypatch, "operaciones", "create")
    engine = db_session.get_bind()
    statements = []

    def capture_sql(*args):
        statements.append(args[2])

    event.listen(engine, "before_cursor_execute", capture_sql)
    try:
        with TestClient(probe_application(permission, engine)) as client:
            response = client.post(
                "/probe?role=ingeniería",
                headers={"Authorization": bearer(record), "X-Role": "ingenieria"},
                json={"role": "ingeniería"},
            )
    finally:
        event.remove(engine, "before_cursor_execute", capture_sql)

    assert response.status_code == 403
    assert_permission_error(response.json()["detail"])
    assert "identity" not in response.json()
    assert record["token"] not in response.text
    assert statements == [], "La denegación debe ocurrir antes de ejecutar SQL"
