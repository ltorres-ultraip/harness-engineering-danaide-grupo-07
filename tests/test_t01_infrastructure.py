"""T01 prepara R1–R29, pero estas pruebas no acreditan criterios funcionales."""

from pathlib import Path
import sys
import tomllib

from fastapi import FastAPI
from fastapi.testclient import TestClient
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
import pytest
from sqlalchemy import text


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_t01_project_declares_python314_runtime_and_test_dependencies():
    project_file = PROJECT_ROOT / "pyproject.toml"
    assert project_file.is_file(), "T01: falta la configuración pyproject.toml"
    with project_file.open("rb") as source:
        project = tomllib.load(source)["project"]

    supported_python = SpecifierSet(project["requires-python"])
    assert "3.14" in supported_python
    assert "3.11" not in supported_python
    assert "3.12" not in supported_python
    assert "3.13" not in supported_python
    assert "3.15" not in supported_python
    assert sys.version_info[:2] == (3, 14), "T01 debe validarse con Python 3.14"

    runtime = {Requirement(item).name.lower() for item in project["dependencies"]}
    testing = {
        Requirement(item).name.lower()
        for item in project["optional-dependencies"]["test"]
    }
    assert {"fastapi", "sqlalchemy"} <= runtime
    assert {"pytest", "httpx"} <= testing


def test_t01_fastapi_application_starts_and_serves_openapi():
    from app.main import app

    assert isinstance(app, FastAPI)
    # El contexto ejecuta el ciclo de vida; no agrega un endpoint funcional.
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert schema["openapi"].startswith("3.")
    assert "info" in schema
    assert "paths" in schema


@pytest.mark.parametrize("synthetic_value", ["sonda-demo-01", "sonda-demo-02"])
def test_t01_sqlite_fixture_starts_clean_for_each_case_and_commits(
    db_session, synthetic_value
):
    engine = db_session.get_bind()
    assert engine.dialect.name == "sqlite"
    existing_table = db_session.execute(
        text("SELECT name FROM sqlite_master WHERE type='table' AND name='t01_probe'")
    ).scalar_one_or_none()
    assert existing_table is None, "La base conserva datos de otro caso de prueba"

    # Tabla técnica de prueba: no implementa el modelo de tickets de T03.
    db_session.execute(text("CREATE TABLE t01_probe (value TEXT NOT NULL)"))
    db_session.execute(
        text("INSERT INTO t01_probe (value) VALUES (:value)"),
        {"value": synthetic_value},
    )
    db_session.commit()

    with engine.connect() as connection:
        assert connection.execute(text("SELECT value FROM t01_probe")).scalars().all() == [
            synthetic_value
        ]
