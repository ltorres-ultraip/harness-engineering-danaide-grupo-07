"""Contratos del runner de CI con procesos simulados y recursos sintéticos."""
import os
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import validar_aplicacion  # noqa: E402


@pytest.fixture
def proyecto(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'demo'\n")
    (tmp_path / "compose.yaml").write_text("services: {}\n")
    (tmp_path / "tests").mkdir()
    return tmp_path


def procesos(monkeypatch, *, fallo=None, reporte_valido=True):
    llamadas = []

    def run(args, **kwargs):
        llamadas.append((args, kwargs))
        if fallo and fallo in args:
            return SimpleNamespace(returncode=17, stdout="", stderr="fallo sintético")
        if "pytest" in args:
            reporte = Path(next(a.split("=", 1)[1] for a in args if a.startswith("--junitxml=")))
            contenido = '<testsuite><testcase name="test_r1_ok"/></testsuite>'
            if not reporte_valido:
                contenido = '<testsuite><testcase name="test_r1_skip"><skipped/></testcase></testsuite>'
            reporte.write_text(contenido)
        salida = "127.0.0.1:55439\n" if "port" in args else ""
        return SimpleNamespace(returncode=0, stdout=salida, stderr="")

    monkeypatch.setattr(validar_aplicacion.subprocess, "run", run)
    return llamadas


def test_ejecuta_toda_la_suite_y_limpia_solo_su_proyecto(proyecto, monkeypatch):
    llamadas = procesos(monkeypatch)
    reporte = proyecto / "reports/mda1.xml"
    assert validar_aplicacion.ejecutar(proyecto, reporte) == 0
    pytest_args, opciones = next((a, k) for a, k in llamadas if "pytest" in a)
    assert pytest_args[:4] == [sys.executable, "-m", "pytest", "tests"]
    assert "addopts=" in pytest_args
    assert "-m" not in pytest_args[4:]
    assert f"--junitxml={reporte}" in pytest_args
    assert opciones["cwd"] == proyecto
    assert "127.0.0.1:55439/" in opciones["env"]["TEST_DATABASE_URL"]
    assert "DATABASE_URL" not in opciones["env"]
    comandos_compose = [a for a, _ in llamadas if a[:2] == ["docker", "compose"]]
    proyectos = {a[a.index("--project-name") + 1] for a in comandos_compose}
    assert len(proyectos) == 1
    assert next(iter(proyectos)).startswith("mda1-ci-")
    assert comandos_compose[-1][-3:] == ["down", "--volumes", "--remove-orphans"]


@pytest.mark.parametrize("fallo", ["up", "pytest"])
def test_fallo_no_se_convierte_en_exito_y_se_limpian_recursos(proyecto, monkeypatch, fallo):
    llamadas = procesos(monkeypatch, fallo=fallo)
    assert validar_aplicacion.ejecutar(proyecto, proyecto / "report.xml") != 0
    assert llamadas[-1][0][-3:] == ["down", "--volumes", "--remove-orphans"]


def test_fallo_de_limpieza_tambien_falla_el_check(proyecto, monkeypatch):
    procesos(monkeypatch, fallo="down")
    assert validar_aplicacion.ejecutar(proyecto, proyecto / "report.xml") != 0


def test_suite_con_omisiones_no_acredita_ejecucion_completa(proyecto, monkeypatch):
    procesos(monkeypatch, reporte_valido=False)
    assert validar_aplicacion.ejecutar(proyecto, proyecto / "report.xml") != 0


def test_no_hereda_configuracion_de_aplicacion_o_compose(proyecto, monkeypatch):
    for key in ("DATABASE_URL", "TEST_DATABASE_URL", "AUTH_IDENTITIES_JSON", "COMPOSE_FILE",
                "COMPOSE_PROFILES", "COMPOSE_PROJECT_NAME"):
        monkeypatch.setenv(key, "configuracion_ajena")
    llamadas = procesos(monkeypatch)
    assert validar_aplicacion.ejecutar(proyecto, proyecto / "report.xml") == 0
    for _, opciones in llamadas:
        assert "configuracion_ajena" not in opciones["env"].values()
    assert os.environ["DATABASE_URL"] == "configuracion_ajena"


@pytest.mark.parametrize("addopts", ['-m "not postgres and not compose"', "-k test_r1_ok"])
def test_no_hereda_filtros_de_pytest_y_conserva_el_entorno_original(proyecto, monkeypatch, addopts):
    monkeypatch.setenv("PYTEST_ADDOPTS", addopts)
    llamadas = procesos(monkeypatch)
    assert validar_aplicacion.ejecutar(proyecto, proyecto / "report.xml") == 0
    for _, opciones in llamadas:
        assert "PYTEST_ADDOPTS" not in opciones["env"]
    assert os.environ["PYTEST_ADDOPTS"] == addopts


def test_sin_archivos_de_aplicacion_no_declara_suite_aprobada(tmp_path, monkeypatch):
    llamadas = procesos(monkeypatch)
    assert validar_aplicacion.ejecutar(tmp_path, tmp_path / "report.xml") != 0
    assert llamadas == []


def test_salida_no_expone_la_credencial_generada(proyecto, monkeypatch, capsys):
    def run(args, **kwargs):
        env = kwargs["env"]
        return SimpleNamespace(returncode=1, stdout="", stderr=env["POSTGRES_PASSWORD"])

    monkeypatch.setattr(validar_aplicacion.subprocess, "run", run)
    monkeypatch.setattr(validar_aplicacion.secrets, "token_hex", lambda _: "marcador_sintetico_ci")
    assert validar_aplicacion.ejecutar(proyecto, proyecto / "report.xml") != 0
    captured = capsys.readouterr()
    assert "marcador_sintetico_ci" not in captured.out + captured.err
