"""T06: HTTP real, configuración externa y SQLite sintético por prueba."""

from contextlib import contextmanager
from datetime import datetime, timedelta
from importlib import reload

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.models import Base, Ticket
from app.schemas import ErrorResponse, TicketDetail
from t03_support import ticket_input
from t04_support import ISSUED_AT, ROLES, ControlledClock, bearer, configure, identity_record


@pytest.fixture
def creation_api(monkeypatch, db_session):
    engine = db_session.get_bind()
    Base.metadata.create_all(engine)
    clock = ControlledClock(ISSUED_AT + timedelta(hours=1))
    records = [identity_record(f"usuario-demo-t06-{i}", role)
               for i, role in enumerate(ROLES)]
    configure(monkeypatch, records)
    monkeypatch.setenv("DATABASE_URL", str(engine.url))

    # Controlar los relojes existentes sin reemplazar autenticación, permisos,
    # validación, modelo, sesiones ni transacciones de la aplicación.
    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return clock.now.astimezone(tz) if tz else clock.now.replace(tzinfo=None)

    monkeypatch.setattr("app.auth.datetime", FrozenDateTime)
    monkeypatch.setattr("app.models.datetime", FrozenDateTime)

    # Un ticket previo permite detectar también pérdida o modificación de datos.
    with Session(engine) as writer:
        writer.add(Ticket.from_create(ticket_input(titulo="Ticket previo sintético"), clock=clock))
        writer.commit()

    class CreationAPI:
        def __init__(self):
            self.clock = clock
            self.records = dict(zip(ROLES, records))
            self.engine = engine

        def snapshot(self):
            with Session(engine) as reader:
                return {
                    str(ticket.id): TicketDetail.model_validate(
                        {name: getattr(ticket, name) for name in TicketDetail.model_fields}
                    ).model_dump(mode="json")
                    for ticket in reader.scalars(select(Ticket))
                }

        @contextmanager
        def client(self):
            # Reejecutar el punto de entrada simula una nueva instancia que lee
            # el entorno. Cada cliente ejecuta además el lifespan real.
            import app.main as main

            application = reload(main).app
            with TestClient(application, raise_server_exceptions=False) as client:
                yield client

        @contextmanager
        def capture_sql(self):
            statements = []

            def capture(connection, cursor, statement, parameters, context, executemany):
                if connection.engine.url.database == engine.url.database:
                    statements.append(statement)

            event.listen(Engine, "before_cursor_execute", capture)
            try:
                yield statements
            finally:
                event.remove(Engine, "before_cursor_execute", capture)

    yield CreationAPI()


def payload(**changes):
    result = ticket_input().model_dump(mode="json")
    result.update(changes)
    return result


def headers(record):
    return {"Authorization": bearer(record)}


def assert_error(response, status, *, field=None):
    assert response.status_code == status, response.text
    detail = response.json()["detail"]
    # Un error por campo o una colección de errores comparten ErrorResponse.
    errors = [ErrorResponse.model_validate(item)
              for item in (detail if isinstance(detail, list) else [detail])]
    assert errors
    assert all(error.code.strip() and error.message.strip() for error in errors)
    if field is not None:
        assert field in {error.field for error in errors}
    return errors


def assert_created(api, response, sent, before):
    assert response.status_code == 201, response.text
    body = response.json()
    assert set(body) == set(TicketDetail.model_fields)
    detail = TicketDetail.model_validate(body)
    assert {name: body[name] for name in sent} == sent
    assert body["estado"] == "abierto"
    assert body["nivel_soporte"] == 1
    assert body["asignacion"] is None
    expected = api.clock.now.astimezone(ISSUED_AT.tzinfo).replace(second=0, microsecond=0)
    assert detail.fecha_creacion.isoformat() == expected.isoformat()
    after = api.snapshot()
    assert body["id"] not in before
    assert after == {**before, body["id"]: body}
    return body


def assert_detail_fields(body, expected):
    """C1: solo SLA adicional en GET; todos los campos persistidos exactos."""
    fields = set(TicketDetail.model_fields)
    assert set(expected) == fields
    assert set(body) == fields | {"sla"}
    assert {name: body[name] for name in fields} == expected


def assert_list_fields(body, expected, *, total=None):
    """C1: sobre exacto y campos persistidos de cada elemento, en su orden."""
    assert set(body) == {"items", "total"}
    assert body["total"] == (len(expected) if total is None else total)
    assert len(body["items"]) == len(expected)
    for item, snapshot in zip(body["items"], expected, strict=True):
        assert_detail_fields(item, snapshot)
