"""Ayudas exclusivas de T03; no cambian las fixtures aprobadas de T01.

Contrato propuesto: Ticket.from_create recibe TicketCreate y un reloj opcional
que devuelve un datetime con zona. Construye el modelo sin hacer commit.
"""

from datetime import datetime, timezone
from pathlib import Path

from app.schemas import TicketCreate


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIXED_NOW = datetime(2026, 12, 4, 13, 30, 47, 123456, tzinfo=timezone.utc)


def ticket_input(**changes):
    payload = {
        "cliente": "cliente-demo-01",
        "categoria": "Red sintética",
        "prioridad": "media",
        "titulo": " Incidente sintético ñ 💧 ",
        "descripcion": "\tDescripción exclusivamente sintética.\n",
    }
    payload.update(changes)
    return TicketCreate.model_validate(payload)


def prepare_model(session):
    # Importación local: permite recolectar todos los tests aun sin el modelo.
    from app.models import Ticket

    Ticket.__table__.metadata.create_all(session.get_bind())
    return Ticket


def migrate_database(engine):
    # La migración se prueba sin metadata.create_all ni una base preexistente.
    config_path = PROJECT_ROOT / "alembic.ini"
    assert config_path.is_file(), "T03: falta alembic.ini para migrar una base vacía"

    from alembic import command
    from alembic.config import Config

    config = Config(str(config_path))
    config.set_main_option("script_location", str(PROJECT_ROOT / "migrations"))
    config.set_main_option("sqlalchemy.url", engine.url.render_as_string(hide_password=False))
    command.upgrade(config, "head")
