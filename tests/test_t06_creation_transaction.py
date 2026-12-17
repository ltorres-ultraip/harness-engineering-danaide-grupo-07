"""D11/R5: fallo después del INSERT, rollback real y siguiente solicitud sana."""

from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from t06_support import assert_created, assert_error, creation_api, headers, payload


def test_t06_r05_persistence_failure_rolls_back_insert_and_allows_next_request(creation_api):
    api = creation_api
    before = api.snapshot()
    flushed = []
    rolled_back = []
    marker = "descripcion-sintetica-fallo-t06-no-exponer"

    def fail_after_insert(session, flush_context):
        if session.get_bind().url.database == api.engine.url.database:
            flushed.append(True)
            raise SQLAlchemyError(marker)

    def capture_rollback(connection):
        if connection.engine.url.database == api.engine.url.database:
            rolled_back.append(True)

    with api.client() as client:
        event.listen(Session, "after_flush_postexec", fail_after_insert)
        event.listen(Engine, "rollback", capture_rollback)
        try:
            with api.capture_sql() as statements:
                response = client.post("/tickets", json=payload(descripcion=marker),
                                       headers=headers(api.records["ingeniería"]))
        finally:
            event.remove(Session, "after_flush_postexec", fail_after_insert)
            event.remove(Engine, "rollback", capture_rollback)

        assert 500 <= response.status_code < 600, response.text
        assert_error(response, response.status_code)
        assert marker not in response.text
        assert flushed == [True], "El fallo debe ocurrir después del flush real"
        assert any(sql.lstrip().upper().startswith("INSERT INTO TICKETS") for sql in statements)
        assert rolled_back, "Debe observarse rollback de la transacción fallida"
        assert api.snapshot() == before

        sent = payload()
        response = client.post("/tickets", json=sent, headers=headers(api.records["ingeniería"]))
        assert_created(api, response, sent, before)
