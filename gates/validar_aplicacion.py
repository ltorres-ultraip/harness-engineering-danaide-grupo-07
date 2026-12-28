"""Ejecuta la suite completa en el host con PostgreSQL temporal de Compose.

Uso: python gates/validar_aplicacion.py --report reports/mda1.xml
Requiere Python/dependencias de la aplicación y acceso a Docker Compose.
No lee .env, no usa una base existente y limpia solo su proyecto con UUID.
"""
import argparse
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
from uuid import uuid4
import xml.etree.ElementTree as ET


def ejecutar(root, reporte):
    root, reporte = Path(root).resolve(), Path(reporte).resolve()
    if not all((root / nombre).exists() for nombre in ("pyproject.toml", "compose.yaml", "tests")):
        print("No se ejecutó la suite: faltan archivos de la aplicación.", file=sys.stderr)
        return 1
    reporte.parent.mkdir(parents=True, exist_ok=True)
    entorno = dict(os.environ)
    entorno.pop("PYTEST_ADDOPTS", None)
    for key in ("DATABASE_URL", "TEST_DATABASE_URL", "AUTH_IDENTITIES_JSON", "AUTH_TOKEN_TTL_HOURS",
                "COMPOSE_FILE", "COMPOSE_PROFILES", "COMPOSE_PROJECT_NAME", "COMPOSE_ENV_FILES"):
        entorno.pop(key, None)
    password = secrets.token_hex(24)
    entorno.update(POSTGRES_USER="mda_ci", POSTGRES_PASSWORD=password,
                   POSTGRES_DB="mda_ci", POSTGRES_TEST_DB="mda_ci_test",
                   TEST_DB_PORT="0", API_PORT="0")
    proyecto = "mda1-ci-" + uuid4().hex

    def correr(comando, etiqueta):
        resultado = subprocess.run(comando, cwd=root, env=entorno.copy(), capture_output=True,
                                   text=True, timeout=1200 if "pytest" in comando else 180)
        if resultado.returncode:
            detalle = (resultado.stdout + resultado.stderr).replace(password, "[omitido]")
            raise RuntimeError(f"{etiqueta}: código {resultado.returncode}\n{detalle[-6000:]}")
        return resultado.stdout

    correcto = True
    with tempfile.TemporaryDirectory(prefix="mda1-ci-") as tmp:
        vacio = Path(tmp) / "empty.env"
        vacio.write_text("", encoding="utf-8")
        compose = ["docker", "compose", "--env-file", str(vacio), "--project-name", proyecto,
                   "--file", str(root / "compose.yaml")]
        try:
            print(f"Preparando base sintética en {proyecto}.", flush=True)
            correr([*compose, "up", "-d", "--wait", "--wait-timeout", "90", "db-test"],
                   "Arranque PostgreSQL")
            publicado = correr([*compose, "port", "db-test", "5432"], "Puerto PostgreSQL")
            puerto = int(publicado.strip().rsplit(":", 1)[1])
            if not 1 <= puerto <= 65535:
                raise ValueError("puerto PostgreSQL inválido")
            entorno["TEST_DATABASE_URL"] = (
                f"postgresql+psycopg://mda_ci:{password}@127.0.0.1:{puerto}/mda_ci_test")
            print("Ejecutando SQLite, PostgreSQL y Compose sin exclusiones predeterminadas.", flush=True)
            salida = correr([sys.executable, "-m", "pytest", "tests", "-o", "addopts=", "-q",
                             "-p", "no:cacheprovider", "-W", "error", f"--junitxml={reporte}"],
                            "Suite de aplicación")
            casos = list(ET.parse(reporte).iter("testcase"))
            if not casos or any(caso.find(tag) is not None for caso in casos
                                for tag in ("failure", "error", "skipped")):
                raise RuntimeError("El reporte no acredita una suite aprobada sin omisiones.")
            print(salida.replace(password, "[omitido]"), end="", flush=True)
        except (OSError, subprocess.TimeoutExpired, RuntimeError, ValueError, IndexError, ET.ParseError) as exc:
            print(str(exc).replace(password, "[omitido]"), file=sys.stderr)
            correcto = False
        finally:
            try:
                correr([*compose, "down", "--volumes", "--remove-orphans"], "Limpieza Compose")
            except (OSError, subprocess.TimeoutExpired, RuntimeError) as exc:
                print(str(exc).replace(password, "[omitido]"), file=sys.stderr)
                correcto = False
    return 0 if correcto else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path("reports/mda1.xml"))
    args = parser.parse_args()
    sys.exit(ejecutar(Path.cwd(), args.report))
