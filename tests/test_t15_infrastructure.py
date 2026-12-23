"""T15: configuración real de Compose, sin exigir daemon para el renderizado."""

import json
from pathlib import Path

import pytest

from t15_compose_support import Compose


pytestmark = pytest.mark.compose


def test_t15_compose_provides_environment_configuration_and_separate_databases(
    compose_file, compose_settings,
):
    stack = Compose(compose_file, compose_settings)
    config = json.loads(stack.run("config", "--format", "json").stdout)
    services = config["services"]
    assert {"api", "db", "db-test"} <= services.keys()
    api = services["api"]
    for key in ("DATABASE_URL", "AUTH_IDENTITIES_JSON", "AUTH_TOKEN_TTL_HOURS"):
        assert api["environment"][key] == compose_settings.env[key]
    build = api["build"]
    dockerfile = Path(build["context"]) / build.get("dockerfile", "Dockerfile")
    assert dockerfile.is_file(), "T15: falta el Dockerfile que utiliza el servicio API"
    assert services["db"]["image"] == services["db-test"]["image"]
    for service, database in (("db", "POSTGRES_DB"), ("db-test", "POSTGRES_TEST_DB")):
        expected = {"POSTGRES_USER": compose_settings.env["POSTGRES_USER"],
                    "POSTGRES_PASSWORD": compose_settings.env["POSTGRES_PASSWORD"],
                    "POSTGRES_DB": compose_settings.env[database]}
        assert expected.items() <= services[service]["environment"].items()
    data_sources = [{volume.get("source") for volume in services[service].get("volumes", [])
                     if volume.get("type") == "volume" and volume.get("source")}
                    for service in ("db", "db-test")]
    assert not data_sources[0] & data_sources[1], "Las bases no deben compartir volumen de datos"


def test_t15_compose_has_no_usable_database_password_default(compose_file, compose_settings):
    compose_settings.env.pop("POSTGRES_PASSWORD")
    result = Compose(compose_file, compose_settings).run("config", "--quiet", check=False)
    assert result.returncode != 0, "Compose debe exigir la contraseña externa de PostgreSQL"
