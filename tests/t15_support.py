"""T15: bases sintéticas aisladas, migraciones reales y clientes sin bypass de acceso."""

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from uuid import UUID, uuid4

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.main import app
from app.models import Ticket
from app.schemas import TicketCreate, TicketDetail
from t06_support import assert_list_fields


ROOT = Path(__file__).resolve().parents[1]
ROLES = ("soporte y producto", "operaciones", "ingeniería")
MINUTE = datetime(2026, 12, 16, 13, 30, tzinfo=timezone.utc)


def payload(**changes):
    value = dict(cliente="cliente-demo-t15", categoria="Red sintética", prioridad="media",
                 titulo="Ticket sintético T15", descripcion="Descripción sintética T15")
    value.update(changes)
    return value


def identities():
    now = datetime.now(timezone.utc)
    return [dict(identity=f"identidad-demo-t15-{index}", role=role,
                 token=f"T15_token_{uuid4().hex}", issued_at=now.isoformat(),
                 expires_at=(now + timedelta(hours=24)).isoformat())
            for index, role in enumerate(ROLES)]


def headers(record):
    return {"Authorization": f"Bearer {record['token']}"}


@dataclass
class Database:
    engine: object
    url: object

    def config(self):
        config = Config(str(ROOT / "alembic.ini"))
        config.set_main_option("script_location", str(ROOT / "migrations"))
        # ConfigParser interpreta %, incluidos los escapes de options/search_path.
        config.set_main_option("sqlalchemy.url", self.url.render_as_string(
            hide_password=False).replace("%", "%%"))
        return config

    def migrate(self):
        command.upgrade(self.config(), "head")

    def seed(self, number, *, minute=MINUTE, **changes):
        ticket = Ticket.from_create(TicketCreate(**payload(**changes)), clock=lambda: minute)
        ticket.id = UUID(int=number)
        with Session(self.engine) as session, session.begin():
            session.add(ticket)
            session.flush()
            return TicketDetail.model_validate(ticket, from_attributes=True).model_dump(mode="json")

    def snapshot(self):
        with Session(self.engine) as session:
            return {str(row.id): TicketDetail.model_validate(
                row, from_attributes=True).model_dump(mode="json")
                for row in session.query(Ticket).all()}


@pytest.fixture
def pg_database():
    raw = os.environ.get("TEST_DATABASE_URL")
    if not raw:
        pytest.fail("T15: falta TEST_DATABASE_URL para la base PostgreSQL sintética separada",
                    pytrace=False)
    try:
        url = make_url(raw)
        assert url.drivername == "postgresql+psycopg" and url.database
        current = os.environ.get("DATABASE_URL")
        if current:
            assert url.database != make_url(current).database
    except (ValueError, AssertionError, SQLAlchemyError):
        pytest.fail("T15: TEST_DATABASE_URL debe usar postgresql+psycopg y una base distinta "
                    "de DATABASE_URL; no se ejecutó SQL", pytrace=False)
    try:
        import psycopg  # noqa: F401 -- comprobar el controlador sin sustituir persistencia
    except ImportError:
        pytest.fail("T15: falta el controlador psycopg para PostgreSQL", pytrace=False)

    admin = create_engine(url, hide_parameters=True)
    schema = f"t15_{uuid4().hex}"
    created = False
    engine = None
    try:
        try:
            with admin.begin() as connection:
                # Identificador generado aquí; nunca proviene de una entrada externa.
                connection.execute(text(f'CREATE SCHEMA "{schema}"'))
            created = True
            options = url.query.get("options", "") + f" -csearch_path={schema}"
            scoped_url = url.update_query_dict({"options": options.strip()})
            engine = create_engine(scoped_url, hide_parameters=True)
            with engine.connect() as connection:
                assert connection.execute(text("SELECT current_schema()")).scalar_one() == schema
        except SQLAlchemyError:
            pytest.fail("T15: no se pudo preparar el esquema PostgreSQL temporal; "
                        "revise la conexión y sus permisos", pytrace=False)
        yield Database(engine, scoped_url)
    finally:
        if engine is not None:
            engine.dispose()
        if created:
            with admin.begin() as connection:
                connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        admin.dispose()


@dataclass
class API:
    database: Database
    records: list

    @contextmanager
    def client(self):
        with TestClient(app) as client:
            yield client


def configure_api(database, monkeypatch):
    records = identities()
    monkeypatch.setenv("DATABASE_URL", database.url.render_as_string(hide_password=False))
    monkeypatch.setenv("AUTH_TOKEN_TTL_HOURS", "24")
    monkeypatch.setenv("AUTH_IDENTITIES_JSON", json.dumps(records))
    database.migrate()
    return API(database, records)


@pytest.fixture
def pg_api(pg_database, monkeypatch):
    return configure_api(pg_database, monkeypatch)


@pytest.fixture(params=["sqlite", pytest.param("postgresql", marks=pytest.mark.postgres)])
def unicode_api(request, tmp_path, monkeypatch):
    if request.param == "postgresql":
        database = request.getfixturevalue("pg_database")
        yield configure_api(database, monkeypatch)
    else:
        url = make_url(f"sqlite+pysqlite:///{tmp_path / 't15.sqlite3'}")
        engine = create_engine(url, hide_parameters=True)
        try:
            yield configure_api(Database(engine, url), monkeypatch)
        finally:
            engine.dispose()


def assert_page(response, expected, *, total=None):
    assert response.status_code == 200
    assert_list_fields(response.json(), expected, total=total)
