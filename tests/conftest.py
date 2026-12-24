"""Infraestructura de pruebas T01; solo bases temporales y datos sintéticos."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


pytest_plugins = ["t15_support", "t15_compose_support"]


@pytest.fixture(scope="function")
def db_session(tmp_path):
    """Una base SQLite nueva por caso, sin leer configuración de producción."""
    engine = create_engine(f"sqlite+pysqlite:///{tmp_path / 'test.sqlite3'}")
    try:
        with Session(engine) as session:
            yield session
    finally:
        engine.dispose()
