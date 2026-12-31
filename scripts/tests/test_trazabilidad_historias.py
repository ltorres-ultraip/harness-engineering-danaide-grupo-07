"""Aislamiento de evidencia por historia, desde las entradas públicas del harness."""

import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pytest


ROOT = Path(__file__).resolve().parents[2]
GATE = ROOT / 'gates/trazabilidad.py'
CIERRE = ROOT / '.agents/skills/cerrar-fase/verificar_cierre.py'


def escribir(root, ruta, texto):
    path = root / ruta
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(texto, encoding='utf-8')
    return path


def registrar(root, historias):
    texto = 'version = 1\n'
    for historia, rutas in historias.items():
        texto += f'\n[historias."{historia}"]\nrutas = {json.dumps(rutas)}\n'
    return escribir(root, 'specs/trazabilidad.toml', texto)


@pytest.fixture
def proyecto(tmp_path):
    escribir(tmp_path, 'specs/001-tickets/spec.md', '# MDA-1\n- **R1.** Crear.\n')
    escribir(tmp_path, 'specs/002-sla/spec.md', '# MDA-4\n- **R1.** Calcular plazo.\n')
    escribir(tmp_path, 'specs/backlog.md', '- [x] MDA-1 Tickets\n- [x] MDA-4 SLA\n')
    escribir(tmp_path, 'tests/test_tickets.py', 'def test_r1_homonimo(): assert True\n')
    escribir(tmp_path, 'tests/mda_4/test_sla.py', 'def test_infraestructura(): assert True\n')
    registrar(tmp_path, {'MDA-1': ['tests/test_tickets.py'], 'MDA-4': ['tests/mda_4']})
    subprocess.run(['git', 'init', '-q', '-b', 'MDA-4-sla', str(tmp_path)], check=True)
    return tmp_path


def ejecutar(root, script, *args):
    entorno = os.environ.copy()
    entorno.pop('PYTEST_ADDOPTS', None)
    entorno.pop('GITHUB_HEAD_REF', None)
    entorno['PYTHONDONTWRITEBYTECODE'] = '1'
    anterior = (root / 'specs/backlog.md').read_bytes()
    result = subprocess.run([sys.executable, str(script), *args], cwd=root, env=entorno,
                            capture_output=True, text=True, encoding='utf-8', timeout=40)
    assert (root / 'specs/backlog.md').read_bytes() == anterior
    assert 'Traceback' not in result.stderr
    return result


@pytest.mark.parametrize('script', [GATE, CIERRE], ids=['gate', 'cierre'])
def test_mda1_no_acredita_criterio_homonimo_de_mda4(proyecto, script):
    result = ejecutar(proyecto, script)
    assert result.returncode == 1, result.stdout + result.stderr
    assert 'R1' in result.stdout + result.stderr


@pytest.mark.parametrize('script', [GATE, CIERRE], ids=['gate', 'cierre'])
def test_prueba_de_su_historia_si_acredita(proyecto, script):
    escribir(proyecto, 'tests/mda_4/test_sla.py', 'def test_r1_homonimo(): assert True\n')
    result = ejecutar(proyecto, script)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize('numero', [5, 6, 40])
@pytest.mark.parametrize('script', [GATE, CIERRE], ids=['gate', 'cierre'])
def test_separacion_persiste_para_siguientes_historias(proyecto, numero, script):
    historia = f'MDA-{numero}'
    escribir(proyecto, 'specs/003-futura/spec.md', f'# {historia}\n- **R1.** Futuro.\n')
    escribir(proyecto, 'specs/backlog.md', f'- [x] MDA-1 Tickets\n- [x] {historia} Futura\n')
    escribir(proyecto, f'tests/mda_{numero}/test_futuro.py', 'def test_infraestructura(): pass\n')
    registrar(proyecto, {'MDA-1': ['tests/test_tickets.py'], historia: [f'tests/mda_{numero}']})
    subprocess.run(['git', '-C', str(proyecto), 'symbolic-ref', 'HEAD',
                    f'refs/heads/{historia}-futura'], check=True)
    result = ejecutar(proyecto, script)
    assert result.returncode == 1
    assert 'R1' in result.stdout + result.stderr


@pytest.mark.parametrize('resultado', ['assert False', 'pytest.skip("sintético")'])
def test_prueba_propia_fallida_u_omitida_no_se_compensa(proyecto, resultado):
    escribir(proyecto, 'tests/mda_4/test_sla.py',
             f'import pytest\ndef test_r1_homonimo(): {resultado}\n')
    result = ejecutar(proyecto, CIERRE, '--perfil', 'sqlite')
    assert result.returncode == 1


@pytest.mark.parametrize('script', [GATE, CIERRE], ids=['gate', 'cierre'])
def test_prueba_sin_registro_no_acredita(proyecto, script):
    escribir(proyecto, 'tests/test_sin_historia.py', 'def test_r1_suelto(): assert True\n')
    result = ejecutar(proyecto, script)
    assert result.returncode == 1


def test_cierre_ejecuta_tambien_regresion_sin_historia(proyecto):
    escribir(proyecto, 'tests/mda_4/test_sla.py', 'def test_r1_propio(): assert True\n')
    escribir(proyecto, 'tests/test_regresion.py', 'def test_regresion(): assert False\n')
    assert ejecutar(proyecto, CIERRE).returncode == 1


def test_regresion_sin_historia_puede_declarar_ids_sin_acreditarlos(proyecto):
    escribir(proyecto, 'tests/mda_4/test_sla.py', 'def test_r1_propio(): assert True\n')
    escribir(proyecto, 'tests/test_regresion.py', 'def test_r99_regresion(): assert True\n')
    result = ejecutar(proyecto, CIERRE)
    assert result.returncode == 0, result.stdout + result.stderr


def test_modulos_homonimos_en_paquetes_de_historias(proyecto):
    (proyecto / 'tests/test_tickets.py').rename(proyecto / 'tests/test_comun.py')
    escribir(proyecto, 'tests/mda_4/__init__.py', '')
    escribir(proyecto, 'tests/mda_4/test_comun.py', 'def test_r1_homonimo(): assert True\n')
    registrar(proyecto, {'MDA-1': ['tests/test_comun.py'], 'MDA-4': ['tests/mda_4']})
    result = ejecutar(proyecto, CIERRE)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize('cuerpo', [
    'def utilidad():\n    def test_r1_anidado(): pass\n',
    'class Utilidad:\n    def test_r1_metodo(self): pass\n',
])
def test_funciones_no_recolectables_no_acreditan(proyecto, cuerpo):
    escribir(proyecto, 'tests/mda_4/test_sla.py', cuerpo)
    assert ejecutar(proyecto, GATE).returncode == 1


def test_metodos_de_clase_test_si_acreditan(proyecto):
    escribir(proyecto, 'tests/mda_4/test_sla.py',
             'class TestPlazos:\n    def test_r1_homonimo(self): assert True\n')
    result = ejecutar(proyecto, CIERRE)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize('script', [GATE, CIERRE], ids=['gate', 'cierre'])
@pytest.mark.parametrize('rutas', [
    {'MDA-1': ['tests/test_tickets.py'], 'MDA-4': ['tests/test_tickets.py']},
    {'MDA-1': ['tests/mda_4'], 'MDA-4': ['tests/mda_4/test_sla.py']},
    {'MDA-1': ['tests'], 'MDA-4': ['tests/mda_4']},
])
def test_asignaciones_superpuestas_se_rechazan(proyecto, script, rutas):
    escribir(proyecto, 'tests/mda_4/test_sla.py', 'def test_r1_propio(): assert True\n')
    registrar(proyecto, rutas)
    result = ejecutar(proyecto, script)
    assert result.returncode == 1


@pytest.mark.parametrize('script', [GATE, CIERRE], ids=['gate', 'cierre'])
@pytest.mark.parametrize('problema', ['criterio', 'historia', 'ruta', 'toml', 'ausente'])
def test_registro_invalido_no_acredita(proyecto, script, problema):
    escribir(proyecto, 'tests/mda_4/test_sla.py', 'def test_r1_propio(): assert True\n')
    if problema == 'criterio':
        escribir(proyecto, 'tests/mda_4/test_sla.py', 'def test_r1_r99_propio(): assert True\n')
    elif problema == 'historia':
        registrar(proyecto, {'MDA-99': ['tests/test_tickets.py'], 'MDA-4': ['tests/mda_4']})
    elif problema == 'ruta':
        registrar(proyecto, {'MDA-1': ['tests/no_existe.py'], 'MDA-4': ['tests/mda_4']})
    elif problema == 'toml':
        escribir(proyecto, 'specs/trazabilidad.toml', 'version = [roto')
    else:
        (proyecto / 'specs/trazabilidad.toml').unlink()
    result = ejecutar(proyecto, script)
    assert result.returncode == 1


@pytest.mark.parametrize('ruta', ['../externo.py', '/tmp/externo.py', 'gates/test_falso.py'])
def test_rutas_ajenas_a_tests_se_rechazan(proyecto, ruta):
    escribir(proyecto, 'tests/mda_4/test_sla.py', 'def test_r1_propio(): assert True\n')
    registrar(proyecto, {'MDA-1': [ruta], 'MDA-4': ['tests/mda_4']})
    assert ejecutar(proyecto, GATE).returncode == 1


def test_archivo_sin_extension_python_no_acredita(proyecto):
    escribir(proyecto, 'tests/test_falso.txt', 'def test_r1_homonimo(): assert True\n')
    registrar(proyecto, {'MDA-1': ['tests/test_tickets.py'], 'MDA-4': ['tests/test_falso.txt']})
    assert ejecutar(proyecto, GATE).returncode == 1


def test_symlink_entre_historias_no_duplica_evidencia(proyecto):
    (proyecto / 'tests/mda_4/test_alias.py').symlink_to('../test_tickets.py')
    assert ejecutar(proyecto, GATE).returncode == 1


def test_fase_solo_con_spec_puede_no_tener_pruebas_registradas(proyecto):
    escribir(proyecto, 'specs/backlog.md', '- [x] MDA-1 Tickets\n- [ ] MDA-4 SLA\n')
    registrar(proyecto, {'MDA-1': ['tests/test_tickets.py']})
    result = ejecutar(proyecto, GATE)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'MDA-4' in result.stdout and 'sin test R1' in result.stdout


@pytest.mark.parametrize('casos', [
    '<testcase file="tests/test_tickets.py" name="test_r1_homonimo"/>',
    '<testcase name="test_r1_homonimo"/>',
    '<testcase file="tests/mda_4/test_sla.py" name="test_r1_inventado"/>',
])
def test_junit_necesita_archivo_y_funcion_de_la_historia(proyecto, casos, monkeypatch):
    escribir(proyecto, 'tests/mda_4/test_sla.py', 'def test_r1_homonimo(): assert True\n')
    spec = importlib.util.spec_from_file_location('cierre_historias', CIERRE)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    reporte = f'<testsuite>{casos}</testsuite>'
    codigo = ('import pathlib,sys; '
              'p=next(a.split("=",1)[1] for a in sys.argv if a.startswith("--junitxml=")); '
              'pathlib.Path(p).write_text(sys.argv[1])')
    monkeypatch.chdir(proyecto)
    monkeypatch.setattr(modulo, 'COMANDO_TESTS', [sys.executable, '-c', codigo, reporte])
    monkeypatch.setattr(sys, 'argv', [str(CIERRE)])
    with patch('sys.stdout', new=io.StringIO()), patch('sys.stderr', new=io.StringIO()):
        assert modulo.main() == 1
