"""Migraciones sin credenciales por defecto ni registro de valores SQL."""

import os

from alembic import context
from sqlalchemy import create_engine, pool

from app.models import Base


config = context.config
# Una URL explícita permite aislar las pruebas de la configuración del servicio.
url = config.get_main_option("sqlalchemy.url") or os.environ.get("DATABASE_URL")
if not url:
    raise RuntimeError("Falta DATABASE_URL o sqlalchemy.url para ejecutar migraciones.")


if context.is_offline_mode():
    context.configure(
        url=url,
        target_metadata=Base.metadata,
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = create_engine(url, poolclass=pool.NullPool, hide_parameters=True)
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=Base.metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()
