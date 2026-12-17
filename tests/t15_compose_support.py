"""T15: proyecto Compose temporal propio; nunca usa volúmenes de otro proyecto."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import time
from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest

from t15_support import ROOT, identities


@pytest.fixture(scope="session")
def compose_file():
    candidates = [ROOT / name for name in (
        "compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml")]
    found = next((path for path in candidates if path.is_file()), None)
    assert found is not None, "T15: falta el archivo Docker Compose de la aplicación"
    return found


@pytest.fixture
def compose_settings(tmp_path):
    records = identities()
    now = datetime.now(timezone.utc)
    expired = dict(identity="identidad-demo-t15-vencida", role="ingeniería",
                   token=f"T15_expired_{uuid4().hex}",
                   issued_at=(now - timedelta(hours=25)).isoformat(),
                   expires_at=(now - timedelta(hours=1)).isoformat())
    user, password = f"demo_{uuid4().hex[:12]}", f"T15_db_{uuid4().hex}"
    env = dict(os.environ)
    for key in ("COMPOSE_FILE", "COMPOSE_PROFILES", "COMPOSE_PROJECT_NAME"):
        env.pop(key, None)
    env.update(POSTGRES_USER=user, POSTGRES_PASSWORD=password, POSTGRES_DB="mda_demo",
               POSTGRES_TEST_DB="mda_demo_test", AUTH_TOKEN_TTL_HOURS="24", API_PORT="0",
               TEST_DB_PORT="0", AUTH_IDENTITIES_JSON=json.dumps([*records, expired]),
               DATABASE_URL=f"postgresql+psycopg://{user}:{password}@db/mda_demo",
               TEST_DATABASE_URL=f"postgresql+psycopg://{user}:{password}@db-test/mda_demo_test")
    # Evitar leer un .env local del checkout. Todo valor usado aquí es sintético.
    empty_env = tmp_path / "empty.env"
    empty_env.write_text("")
    empty_env.chmod(0o600)
    return SimpleNamespace(env=env, records=records, expired=expired,
                           empty_env=empty_env, project=f"mda1-t15-{uuid4().hex}")


@dataclass
class Compose:
    file: Path
    settings: object
    base_url: str = ""

    def run(self, *args, check=True):
        try:
            result = subprocess.run(
                ["docker", "compose", "--env-file", str(self.settings.empty_env),
                 "--project-name", self.settings.project, "--file", str(self.file), *args],
                cwd=ROOT, env=self.settings.env, capture_output=True, text=True, timeout=180,
            )
        except (OSError, subprocess.TimeoutExpired):
            pytest.fail("T15: no se pudo ejecutar Docker Compose o agotó 180 segundos", pytrace=False)
        if check and result.returncode:
            detail = result.stderr
            values = [self.settings.env.get("POSTGRES_PASSWORD", ""),
                      *(record["token"] for record in self.settings.records),
                      self.settings.expired["token"]]
            for value in values:
                if value:
                    detail = detail.replace(value, "[credencial sintética omitida]")
            pytest.fail(f"T15: Docker Compose falló (código {result.returncode}): {detail[-3000:]}",
                        pytrace=False)
        return result

    def sql(self, query, *, service="db"):
        name = "POSTGRES_TEST_DB" if service == "db-test" else "POSTGRES_DB"
        return self.run("exec", "-T", service, "psql", "-X", "-U",
                        self.settings.env["POSTGRES_USER"], "-d", self.settings.env[name],
                        "-v", "ON_ERROR_STOP=1", "-qAt", "-c", query).stdout.strip()

    def python(self, source):
        return self.run("exec", "-T", "api", "python", "-c", source).stdout.strip()

    def request(self, method, path, **kwargs):
        return httpx.request(method, self.base_url + path, timeout=10, **kwargs)

    def ready(self):
        port = self.run("port", "api", "8000").stdout.strip().rsplit(":", 1)[1]
        self.base_url = f"http://127.0.0.1:{int(port)}"
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            try:
                if self.request("GET", "/openapi.json").status_code == 200:
                    return
            except httpx.TransportError:
                pass
            time.sleep(0.2)
        pytest.fail("T15: la API desplegada no respondió OpenAPI en 30 segundos", pytrace=False)

    def recreate(self, **changes):
        self.settings.env.update(changes)
        self.run("up", "-d", "--no-deps", "--force-recreate", "api")
        self.ready()


@pytest.fixture
def compose_stack(compose_file, compose_settings):
    stack = Compose(compose_file, compose_settings)
    try:
        stack.run("up", "-d", "--wait", "--wait-timeout", "90", "db", "db-test")
        stack.run("build", "api")
        stack.run("run", "--rm", "--no-deps", "api", "python", "-m", "alembic", "upgrade", "head")
        stack.run("up", "-d", "--no-deps", "api")
        stack.ready()
        yield stack
    finally:
        # El nombre es un UUID generado por esta fixture. Solo borra sus recursos.
        stack.run("down", "--volumes", "--remove-orphans")
