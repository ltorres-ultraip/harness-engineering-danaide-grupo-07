import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trazabilidad  # noqa: E402

SPEC = """# MDA-1 — Tickets

- **R1.** When x, the system shall y.
- **R2.** When z, the system shall w.
"""


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.delenv("GITHUB_HEAD_REF", raising=False)
    (tmp_path / "specs/001-tickets").mkdir(parents=True)
    (tmp_path / "specs/001-tickets/spec.md").write_text(SPEC, encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_tickets.py").write_text('', encoding='utf-8')
    (tmp_path / "specs/trazabilidad.toml").write_text(
        'version = 1\n[historias."MDA-1"]\nrutas = ["tests/test_tickets.py"]\n',
        encoding='utf-8',
    )
    return tmp_path


def backlog(repo, marca):
    (repo / "specs/backlog.md").write_text(
        f"- [{marca}] [MDA-1](../README.md) Tickets → [spec](001-tickets/spec.md)\n"
        "- [ ] [MDA-2](../README.md) Asignar\n", encoding="utf-8")


def test_fase_tachada_sin_tests_frena(repo, capsys):
    backlog(repo, "x")
    (repo / "tests/test_tickets.py").write_text("def test_r1_crea():\n    pass\n", encoding="utf-8")
    assert trazabilidad.main() == 1
    assert "R2" in capsys.readouterr().out


def test_fase_tachada_con_todos_los_tests_pasa(repo):
    backlog(repo, "x")
    (repo / "tests/test_tickets.py").write_text(
        "def test_r1_crea():\n    pass\n\ndef test_r2_otra():\n    pass\n", encoding="utf-8")
    assert trazabilidad.main() == 0


def test_fase_sin_tachar_solo_avisa(repo, capsys):
    backlog(repo, " ")
    assert trazabilidad.main() == 0
    assert "sin test R1, R2" in capsys.readouterr().out


def test_avisa_si_falta_tachar_en_la_rama_de_la_fase(repo, capsys, monkeypatch):
    backlog(repo, " ")
    monkeypatch.setenv("GITHUB_HEAD_REF", "MDA-1-tickets")
    (repo / "tests/test_tickets.py").write_text(
        "def test_r1_crea():\n    pass\n\ndef test_r2_otra():\n    pass\n", encoding="utf-8")
    assert trazabilidad.main() == 0
    assert "sigue sin tachar" in capsys.readouterr().out


def test_spec_por_encabezado_sin_link(repo):
    (repo / "specs/backlog.md").write_text("- [x] MDA-1 Tickets\n", encoding="utf-8")
    assert trazabilidad.main() == 1


def test_sin_backlog_pasa(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert trazabilidad.main() == 0


@pytest.mark.parametrize("prefijo", ["r1_r2", "r01_r02", "R01_R02"])
def test_criterios_compartidos_en_un_test_cuentan_todos(repo, prefijo):
    backlog(repo, "x")
    (repo / "tests/test_tickets.py").write_text(
        f"def test_{prefijo}_contrato_compartido():\n    pass\n", encoding="utf-8")
    assert trazabilidad.main() == 0


def test_criterio_realmente_ausente_sigue_bloqueando(repo, capsys):
    backlog(repo, "x")
    (repo / "specs/001-tickets/spec.md").write_text(
        SPEC + "- **R3.** When a, the system shall b.\n", encoding="utf-8")
    (repo / "tests/test_tickets.py").write_text(
        "async def test_r01_r02_contrato():\n    pass\n", encoding="utf-8")
    assert trazabilidad.main() == 1
    salida = capsys.readouterr().out
    assert "le faltan tests: R3." in salida


def test_ids_dentro_de_la_descripcion_no_acreditan_otro_criterio(repo):
    backlog(repo, "x")
    (repo / "tests/test_tickets.py").write_text(
        "def test_r1_rechaza_texto_r2_en_payload():\n    pass\n", encoding="utf-8")
    assert trazabilidad.main() == 1


@pytest.mark.parametrize("carpeta", [".cursor", ".agents", ".codex", "gates", "evals"])
def test_tests_del_harness_no_acreditan_la_aplicacion(repo, carpeta):
    backlog(repo, "x")
    (repo / carpeta).mkdir(exist_ok=True)
    (repo / carpeta / "test_fixture.py").write_text(
        "def test_r1_r2_fixture():\n    pass\n", encoding="utf-8")
    assert trazabilidad.main() == 1


@pytest.mark.parametrize("inicio", ['"""', 'ejemplo = """'])
def test_definiciones_en_texto_multilinea_no_acreditan_criterios(repo, capsys, inicio):
    backlog(repo, "x")
    (repo / "tests/test_tickets.py").write_text(
        f'{inicio}\ndef test_r1_documentado():\n    pass\n"""\n'
        '\ndef test_r2_real():\n    pass\n', encoding="utf-8")
    assert trazabilidad.main() == 1
    assert trazabilidad.tests_por_criterio() == {('MDA-1', 2)}
    assert "le faltan tests: R1." in capsys.readouterr().out


@pytest.mark.parametrize("declaracion", ["def", "async def"])
def test_funciones_reales_con_bom_acreditan_criterios(repo, declaracion):
    backlog(repo, "x")
    (repo / "tests/test_tickets.py").write_text(
        f"{declaracion} test_R01_R02_contrato():\n    pass\n", encoding="utf-8-sig")
    assert trazabilidad.main() == 0


def test_sintaxis_invalida_falla_sin_acreditar_criterios(repo, capsys):
    backlog(repo, "x")
    (repo / "tests/test_tickets.py").write_text(
        "def test_r1_r2_roto(:\n", encoding="utf-8")
    assert trazabilidad.main() == 1
    salida = capsys.readouterr()
    assert "No se pudieron analizar las pruebas" in salida.out
    assert "test_tickets.py" in salida.out
    assert "Traceback" not in salida.out + salida.err
