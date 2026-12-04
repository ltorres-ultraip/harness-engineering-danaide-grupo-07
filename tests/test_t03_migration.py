"""T03: migración real sobre SQLite vacío, independiente de create_all."""

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from t03_support import FIXED_NOW, migrate_database, ticket_input


def test_t03_initial_migration_upgrades_an_empty_database(db_session):
    engine = db_session.get_bind()
    assert inspect(engine).get_table_names() == []

    migrate_database(engine)

    inspector = inspect(engine)
    assert {"tickets", "alembic_version"} <= set(inspector.get_table_names())
    columns = {column["name"]: column for column in inspector.get_columns("tickets")}
    required = {
        "id", "cliente", "categoria", "prioridad", "titulo", "descripcion",
        "fecha_creacion", "estado", "nivel_soporte",
    }
    assert required | {"asignacion"} <= set(columns)
    assert all(not columns[name]["nullable"] for name in required)
    assert columns["asignacion"]["nullable"]
    assert inspector.get_pk_constraint("tickets")["constrained_columns"] == ["id"]
    with engine.connect() as connection:
        assert connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one()


def test_t03_r05_r06_r07_migrated_schema_matches_model_and_preserves_data_on_upgrade(
    db_session,
):
    engine = db_session.get_bind()
    migrate_database(engine)

    # No se llama a prepare_model/create_all: la tabla solo proviene de Alembic.
    from app.models import Ticket

    payload = ticket_input()
    with Session(engine) as writer:
        ticket = Ticket.from_create(payload, clock=lambda: FIXED_NOW)
        writer.add(ticket)
        writer.commit()
        ticket_id = ticket.id

    migrate_database(engine)

    with Session(engine) as reader:
        stored = reader.get(Ticket, ticket_id)
        assert stored is not None
        assert {name: getattr(stored, name) for name in type(payload).model_fields} == payload.model_dump()
        assert stored.fecha_creacion.isoformat() == "2026-12-04T10:30:00-03:00"
        assert stored.estado == "abierto"
        assert stored.nivel_soporte == 1
        assert stored.asignacion is None
