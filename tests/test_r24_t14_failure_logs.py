"""R24: errores reales de persistencia, rollback y configuración sin filtraciones."""

import pytest
from uuid import uuid4
from sqlalchemy import event
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models import Ticket
from t06_support import assert_error, creation_api
from t14_support import LEVELS, assert_private_logs, invoke, log_api, service_logs


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("operation", ["create", "detail", "list", "search"])
def test_r24_missing_schema_failure_does_not_log_sensitive_request_or_sql_parameters(
    log_api, caplog, operation, level,
):
    api = log_api
    # Solo se elimina la tabla de esta base temporal para provocar un error
    # SQLite real; no se sustituye el driver ni el handler HTTP.
    Ticket.__table__.drop(api.engine)
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog, level) as records:
        response = invoke(api, client, operation)
    assert_error(response, 500)
    assert statements
    assert all(marker not in response.text for marker in api.markers.values())
    assert_private_logs(api, records)


@pytest.mark.parametrize("level", LEVELS)
def test_r24_failure_after_real_insert_rolls_back_without_logging_body_or_exception_marker(
    log_api, caplog, level,
):
    api = log_api
    before = api.snapshot()
    flushed = []

    def fail_after_insert(session, flush_context):
        if session.get_bind().url.database == api.engine.url.database:
            flushed.append(True)
            raise SQLAlchemyError(api.markers["failure"])

    with api.client() as client:
        event.listen(Session, "after_flush_postexec", fail_after_insert)
        try:
            with api.capture_sql() as statements, service_logs(caplog, level) as records:
                response = invoke(api, client, "create")
        finally:
            event.remove(Session, "after_flush_postexec", fail_after_insert)
    assert_error(response, 500)
    assert flushed == [True]
    assert any(sql.lstrip().upper().startswith("INSERT INTO TICKETS") for sql in statements)
    assert api.snapshot() == before
    assert all(marker not in response.text for marker in api.markers.values())
    assert_private_logs(api, records)


@pytest.mark.parametrize("configuration", [
    "missing-auth", "invalid-auth", "missing-database", "invalid-database",
])
@pytest.mark.parametrize("operation", ["create", "detail", "list", "search"])
def test_r24_unavailable_configuration_does_not_log_environment_or_credentials(
    log_api, monkeypatch, caplog, configuration, operation,
):
    api = log_api
    before = api.snapshot()
    if configuration == "missing-auth":
        monkeypatch.delenv("AUTH_IDENTITIES_JSON")
    elif configuration == "invalid-auth":
        # JSON malformado con un token sintético: no debe propagarse en trazas.
        monkeypatch.setenv("AUTH_IDENTITIES_JSON", '[{"token":"' + api.records["ingeniería"]["token"])
    elif configuration == "missing-database":
        monkeypatch.delenv("DATABASE_URL")
    else:
        monkeypatch.setenv("DATABASE_URL", "invalid-database-url-" + api.markers["query"])
    # La captura incluye el lifespan, donde se carga la configuración externa.
    with service_logs(caplog) as records, api.capture_sql() as statements, api.client() as client:
        response = invoke(api, client, operation)
    assert_error(response, 503)
    assert statements == []
    assert api.snapshot() == before
    assert_private_logs(api, records)


@pytest.mark.parametrize("level", LEVELS)
def test_r12_r24_nonexistent_ticket_has_private_not_found_logs(log_api, caplog, level):
    api = log_api
    missing_id = str(uuid4())
    before = api.snapshot()
    assert missing_id not in before
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog, level) as records:
        response = client.get("/tickets/" + missing_id, params={"q": api.markers["query"]},
                              headers={"Authorization": "Bearer " + api.records["ingeniería"]["token"]})
    assert_error(response, 404, field="id")
    assert statements
    assert api.snapshot() == before
    assert_private_logs(api, records)
