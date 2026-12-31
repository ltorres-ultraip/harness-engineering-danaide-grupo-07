"""Registro de evidencia por (historia, criterio), sin ejecutar ni importar los tests."""

import ast
from pathlib import Path, PurePosixPath
import re
import tomllib


CRITERIO = re.compile(r'^\s*(?:[-*]\s+)?(?:\*\*)?R(\d+)(?:\*\*|\s*[.:)–—-])', re.M | re.I)
HISTORIA = re.compile(r'(?<![\w-])MDA-[1-9]\d*(?!\d)', re.I)


def ids_del_test(nombre):
    """Solo IDs consecutivos tras test_; parámetros y descripción no acreditan."""
    funcion = nombre.split('[', 1)[0]
    if not funcion.startswith('test_'):
        return set()
    ids = set()
    for parte in funcion[5:].split('_'):
        match = re.fullmatch(r'r(\d+)', parte, re.I)
        if match is None:
            break
        ids.add(int(match.group(1)))
    return ids


def leer_specs(root):
    specs = {}
    for path in sorted((root / 'specs').glob('*/spec.md')):
        texto = path.read_text(encoding='utf-8-sig')
        historias = {m.upper() for linea in texto.splitlines()[:5] for m in HISTORIA.findall(linea)}
        if len(historias) != 1:
            raise ValueError(f'{path.relative_to(root)}: se esperaba una historia en las primeras cinco líneas')
        historia = historias.pop()
        if historia in specs:
            raise ValueError(f'{historia}: más de un spec')
        numeros = [int(n) for n in CRITERIO.findall(texto)]
        if not numeros or len(numeros) != len(set(numeros)):
            raise ValueError(f'{historia}: no hay criterios válidos o hay identificadores repetidos')
        specs[historia] = (path.resolve(), set(numeros))
    return specs


def funciones_test(path):
    """Funciones de módulo y métodos de clases Test; no funciones anidadas ni ejemplos."""
    tree = ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
    nombres = set()

    def visitar(nodes):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith('test_'):
                    nombres.add(node.name)
            elif isinstance(node, ast.ClassDef) and node.name.startswith('Test'):
                visitar(node.body)

    visitar(tree.body)
    return nombres


def ruta_de_prueba(root, valor):
    if not isinstance(valor, str) or '\\' in valor:
        raise ValueError('la ruta de pruebas debe ser texto relativo con separadores /')
    ruta = PurePosixPath(valor)
    if ruta.is_absolute() or '..' in ruta.parts or len(ruta.parts) < 2 or ruta.parts[0] != 'tests':
        raise ValueError(f'ruta fuera de tests/ o demasiado amplia: {valor}')
    path = (root / ruta).resolve()
    if not path.is_relative_to(root / 'tests'):
        raise ValueError(f'ruta fuera de tests/: {valor}')
    return path


def cargar(root):
    """Devuelve specs y archivos: ruta canónica -> (historia, nombres de funciones test)."""
    root = Path(root).resolve()
    specs = leer_specs(root)
    registro = root / 'specs/trazabilidad.toml'
    with registro.open('rb') as stream:
        datos = tomllib.load(stream)
    if set(datos) != {'version', 'historias'} or type(datos['version']) is not int or datos['version'] != 1:
        raise ValueError('registro de trazabilidad: se esperaba version = 1 y tabla historias')
    historias = datos['historias']
    if not isinstance(historias, dict):
        raise ValueError('registro de trazabilidad: historias debe ser una tabla')
    rutas = []
    for historia, configuracion in historias.items():
        if historia not in specs:
            raise ValueError(f'{historia}: historia sin spec único')
        if not isinstance(configuracion, dict) or set(configuracion) != {'rutas'}:
            raise ValueError(f'{historia}: se esperaba únicamente una lista rutas')
        valores = configuracion['rutas']
        if not isinstance(valores, list) or not valores:
            raise ValueError(f'{historia}: rutas debe ser una lista no vacía')
        for valor in valores:
            path = ruta_de_prueba(root, valor)
            if not path.exists():
                raise ValueError(f'{historia}: no existe la ruta {valor}')
            for otra, propietaria in rutas:
                if path.is_relative_to(otra) or otra.is_relative_to(path):
                    raise ValueError(f'asignaciones superpuestas: {historia}/{valor} y {propietaria}/{otra.relative_to(root)}')
            rutas.append((path, historia))
    archivos = {}
    for path, historia in rutas:
        candidatos = sorted(path.rglob('*.py')) if path.is_dir() else [path]
        for archivo in candidatos:
            if archivo.suffix != '.py' or not (archivo.name.startswith('test_') or archivo.name.endswith('_test.py')):
                if not path.is_dir():
                    raise ValueError(f'{historia}: no es un archivo de pruebas: {archivo.relative_to(root)}')
                continue
            real = archivo.resolve()
            if not real.is_relative_to(root / 'tests'):
                raise ValueError(f'{historia}: prueba fuera de tests/: {archivo.relative_to(root)}')
            if real in archivos:
                raise ValueError(f'asignaciones superpuestas para {archivo.relative_to(root)}')
            nombres = funciones_test(real)
            ids = set().union(*(ids_del_test(nombre) for nombre in nombres))
            desconocidos = ids - specs[historia][1]
            if desconocidos:
                raise ValueError(f'{historia}: criterios inexistentes en {archivo.relative_to(root)}: {sorted(desconocidos)}')
            archivos[real] = (historia, nombres)
    return specs, archivos


def cobertura(archivos):
    """Las claves incluyen siempre la historia: MDA-1/R1 no cubre MDA-4/R1."""
    return {(historia, criterio)
            for historia, nombres in archivos.values()
            for nombre in nombres for criterio in ids_del_test(nombre)}


def evidencia_junit(case, root, archivos):
    """Acredita un resultado por su archivo registrado y su función, nunca solo por nombre."""
    nombre = case.get('name', '').split('[', 1)[0]
    ids = ids_del_test(nombre)
    if not ids:
        return set()
    archivo = case.get('file')
    if not archivo:
        raise ValueError(f'JUnit sin archivo de origen para {nombre}; se requiere junit_family=xunit1')
    path = ruta_de_prueba(Path(root).resolve(), archivo)
    if path not in archivos:
        return set()  # Regresión sin historia: se ejecuta, pero no acredita criterios.
    historia, nombres = archivos[path]
    if nombre not in nombres:
        raise ValueError(f'JUnit refiere a una función no registrada: {archivo}::{nombre}')
    return {(historia, criterio) for criterio in ids}
