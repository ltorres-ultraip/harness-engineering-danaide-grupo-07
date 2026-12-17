"""Informa la verificación de una fase sin modificar el backlog.

Uso: python .agents/skills/cerrar-fase/verificar_cierre.py [--check] [--perfil completo|sqlite]
El perfil completo es el predeterminado. SQLite informa una verificación parcial.
Solo los IDs consecutivos tras test_ vinculan criterios, como test_r1_r2_...;
se ignoran mayúsculas y ceros iniciales. Esto no prueba cobertura funcional.

Ajustar COMANDO_TESTS si se ejecuta pytest dentro de un contenedor. La revisión humana
y el cierre de fase son pasos posteriores, fuera de este script.
"""
import argparse
import ast
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

# Comando de tests. El verificador le agrega --junitxml=<archivo> al final.
# Con Docker, por ejemplo: ['docker', 'compose', 'run', '--rm', '-v', '{tmp}:/tmp/cierre', 'api',
# 'pytest', 'tests', '-q'] y REPORTE_EN_CONTENEDOR = '/tmp/cierre/pytest.xml'.
COMANDO_TESTS = [sys.executable, '-m', 'pytest', 'tests', '-q', '-p', 'no:cacheprovider', '-W', 'error']
CARPETA_TESTS = 'tests'
REPORTE_EN_CONTENEDOR = None  # ruta del reporte vista desde el comando, si no corre local

# Un criterio es una línea que empieza con R<n> seguido de punto, dos puntos, guion o negrita:
# «- **R1.** …», «- R1. …», «**R1. Creación:** …», «- **R1 — H4:** …», «R1. …».
CRITERIO = re.compile(r'^\s*(?:[-*]\s+)?(?:\*\*)?R(\d+)(?:\*\*|\s*[.:)–—-])', re.M | re.I)
ID_EN_NOMBRE = re.compile(r'r(\d+)', re.I)


def ids_del_test(nombre):
    """Solo los IDs consecutivos tras test_; descripción y parámetros no acreditan."""
    funcion = nombre.split('[', 1)[0]
    if not funcion.startswith('test_'):
        return set()
    ids = set()
    for parte in funcion[5:].split('_'):
        match = ID_EN_NOMBRE.fullmatch(parte)
        if match is None:
            break
        ids.add(int(match.group(1)))
    return ids


def fail(message):
    print(f"VERIFICACIÓN NO SATISFACTORIA: {message}", file=sys.stderr)
    return 1


def lista(numeros):
    return ', '.join(f'R{n}' for n in sorted(numeros)) or 'ninguno'


def tests_por_nombre(carpeta):
    """Criterios que tienen al menos un test con su id en el nombre (sin correrlos)."""
    encontrados = set()
    for archivo in carpeta.rglob('test*.py'):
        tree = ast.parse(archivo.read_text(encoding='utf-8-sig'), filename=str(archivo))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                encontrados.update(ids_del_test(node.name))
    return encontrados


def main():
    # Una salida UTF-8 consistente también al redirigir desde PowerShell/cp1252.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verificar sin modificar el backlog (único modo).')
    parser.add_argument('--perfil', choices=('completo', 'sqlite'), default='completo')
    args = parser.parse_args()
    root = Path.cwd()
    branch = subprocess.run(['git', 'branch', '--show-current'], cwd=root, text=True,
                            capture_output=True, check=False)
    key_match = re.search(r'(?<![\w-])MDA-\d+(?!\d)', branch.stdout, re.I)
    if branch.returncode or not key_match:
        return fail('la rama actual no identifica una fase MDA-n')
    key = key_match.group().upper()
    key_re = re.compile(rf'(?<![\w-]){re.escape(key)}(?!\d)', re.I)
    specs = []
    for path in (root / 'specs').glob('*/spec.md'):
        lines = path.read_text(encoding='utf-8-sig').splitlines()[:5]
        if any(key_re.search(line) for line in lines):
            specs.append(path)
    if len(specs) != 1:
        return fail(f'se esperaba un spec de {key}; encontrados: {len(specs)}')
    numbers = [int(n) for n in CRITERIO.findall(specs[0].read_text(encoding='utf-8-sig'))]
    if not numbers or len(numbers) != len(set(numbers)):
        return fail('no hay criterios R<n> válidos o hay identificadores repetidos')
    expected = set(numbers)
    carpeta = root / CARPETA_TESTS
    if not carpeta.is_dir():
        return fail(f'falta la carpeta {CARPETA_TESTS}; criterios sin test: {lista(expected)}')
    try:
        con_nombre = tests_por_nombre(carpeta) & expected
    except (OSError, UnicodeError, SyntaxError) as exc:
        return fail(f'no se pudieron analizar las pruebas: {exc}')
    detalle = f'con test por nombre: {lista(con_nombre)}; sin test: {lista(expected - con_nombre)}'
    backlog = root / 'specs' / 'backlog.md'
    if not backlog.is_file():
        return fail('falta specs/backlog.md')
    matches = [line for line in backlog.read_text(encoding='utf-8-sig').splitlines()
               if re.match(r'^\s*- \[[ xX]\]', line) and key_re.search(line)]
    if len(matches) != 1:
        return fail(f'se esperaba una casilla de {key}; encontradas: {len(matches)}')

    alcance = 'completo' if args.perfil == 'completo' else 'sqlite (verificación parcial)'
    print(f'Fase: {key}. Perfil: {alcance}.', flush=True)
    with tempfile.TemporaryDirectory(prefix='cierre-fase-') as tmp:
        report = Path(tmp) / 'pytest.xml'
        destino = REPORTE_EN_CONTENEDOR or str(report)
        # El perfil explícito reemplaza los filtros de pyproject.toml y PYTEST_ADDOPTS.
        marcador = '' if args.perfil == 'completo' else 'not postgres and not compose'
        comando = [parte.replace('{tmp}', tmp) for parte in COMANDO_TESTS] + [
            '-o', 'addopts=', '-m', marcador, f'--junitxml={destino}',
        ]
        entorno = os.environ.copy()
        entorno.pop('PYTEST_ADDOPTS', None)
        entorno['PYTHONIOENCODING'] = 'utf-8'
        try:
            result = subprocess.run(comando, cwd=root, env=entorno, check=False)
        except OSError as exc:
            return fail(f'no se pudo correr los tests ({exc}). Sin correr: {detalle}')
        if result.returncode != 0 or not report.is_file():
            return fail(f'los tests fallaron o no produjeron reporte (código {result.returncode}). '
                        f'Sin correr: {detalle}')
        try:
            document = ET.parse(report)
        except (ET.ParseError, OSError) as exc:
            return fail(f'reporte de pytest inválido: {exc}')
        casos = list(document.iter('testcase'))
        if not casos:
            return fail('el reporte de pytest no contiene casos')
        passed = set()
        omitidos = 0
        for case in casos:
            if any(case.find(tag) is not None for tag in ('failure', 'error')):
                return fail('el reporte contiene pruebas fallidas o errores')
            if case.find('skipped') is not None:
                omitidos += 1
                continue
            passed.update(ids_del_test(case.get('name', '')))
        missing = expected - passed
        if missing:
            return fail(f'sin test aprobado: {lista(missing)}. {detalle}')
        if args.perfil == 'completo' and omitidos:
            return fail(f'{omitidos} pruebas omitidas: no se acredita una verificación completa')
    print(f'{key}: criterios con test aprobado: {lista(expected & passed)}.')
    print(f'Verificación satisfactoria ({alcance}); {len(casos)} casos, {omitidos} omitidos. '
          'Backlog sin modificar. La revisión humana y el cierre siguen siendo pasos separados.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
