"""Regla compartida: editar aplicación solo en una fase con spec; adaptadores JSON nativos."""

import argparse
import json
import ntpath
from pathlib import Path, PureWindowsPath
import re
import subprocess
import sys


LIBRES = ('specs/', 'docs/', '.agents/', '.cursor/', '.codex/', '.github/', 'scripts/')
CLAVE = re.compile(r'(?<![\w-])MDA-\d+(?!\d)', re.I)
RUTA_PATCH = re.compile(r'^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$', re.M)


def rutas_del_evento(evento):
    rutas = []

    def recorrer(valor, clave=''):
        if isinstance(valor, dict):
            for key, item in valor.items():
                recorrer(item, key)
        elif isinstance(valor, list):
            for item in valor:
                recorrer(item, clave)
        elif isinstance(valor, str):
            if 'path' in clave.lower() or clave.lower() in ('file', 'target'):
                rutas.append(valor)
            elif clave == 'command':
                rutas.extend(ruta.rstrip('\r') for ruta in RUTA_PATCH.findall(valor))

    entrada = evento.get('tool_input', evento)
    if isinstance(entrada, str):
        try:
            entrada = json.loads(entrada)
        except ValueError:
            entrada = {'command': entrada}
    recorrer(entrada)
    return rutas


def relativa(ruta, raiz, cwd=None):
    # PureWindowsPath permite comprobar rutas Windows incluso desde Linux.
    if PureWindowsPath(str(raiz)).drive:
        base = PureWindowsPath(ntpath.normpath(str(raiz)))
        path = PureWindowsPath(ruta)
        if not path.is_absolute():
            path = PureWindowsPath(str(cwd or raiz)) / path
        path = PureWindowsPath(ntpath.normpath(str(path)))
        if sys.platform == 'win32':
            # Git y cwd pueden usar nombres largos, alias 8.3 o junctions distintos.
            # realpath resuelve también los padres existentes de archivos nuevos.
            base = PureWindowsPath(ntpath.realpath(str(base)))
            path = PureWindowsPath(ntpath.realpath(str(path)))
    else:
        base = Path(raiz).resolve()
        path = Path(ruta.replace('\\', '/'))
        if not path.is_absolute():
            path = Path(cwd or raiz) / path
        path = path.resolve()
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()


def es_libre(ruta):
    return (ruta.startswith(LIBRES) or ruta.endswith('.md')
            or ('/' not in ruta and ruta.startswith('.')))


def decidir(rutas, raiz, cwd, rama):
    if not rutas or all(es_libre(relativa(ruta, raiz, cwd)) for ruta in rutas):
        return True, ''
    clave = CLAVE.search(rama)
    if not clave:
        return False, f"Hook spec_primero: la rama '{rama}' no identifica una fase MDA-n."
    clave = clave.group().upper()
    propia = re.compile(rf'(?<![\w-]){re.escape(clave)}(?!\d)', re.I)
    for spec in (Path(raiz) / 'specs').glob('*/spec.md'):
        if any(propia.search(line) for line in spec.read_text(encoding='utf-8-sig').splitlines()[:5]):
            return True, ''
    return False, f'Hook spec_primero: {clave} todavía no tiene spec en specs/*/spec.md.'


def respuesta(permitir, mensaje, agente):
    if agente == 'codex':
        if permitir:
            return {}  # No altera las decisiones del sandbox ni sus permisos.
        return {'hookSpecificOutput': {
            'hookEventName': 'PreToolUse',
            'permissionDecision': 'deny',
            'permissionDecisionReason': mensaje,
        }}
    salida = {'permission': 'allow' if permitir else 'deny'}
    if mensaje:
        salida.update(user_message=mensaje, agent_message=mensaje)
    return salida


def main(agente=None):
    if agente is None:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument('--agente', choices=('cursor', 'codex'), required=True)
        agente = parser.parse_args().agente
    try:
        evento = json.loads(sys.stdin.read() or '{}')
        cwd = Path(evento.get('cwd') or Path.cwd())
        result = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=cwd,
                                capture_output=True, text=True, encoding='utf-8', check=True)
        raiz = Path(result.stdout.strip())
        rama = subprocess.run(['git', 'branch', '--show-current'], cwd=raiz,
                              capture_output=True, text=True, encoding='utf-8', check=True).stdout.strip()
        permitir, mensaje = decidir(rutas_del_evento(evento), raiz, cwd, rama)
    except Exception:
        # Conserva el comportamiento original: guía de trabajo, no barrera de seguridad.
        permitir, mensaje = True, ''
    print(json.dumps(respuesta(permitir, mensaje, agente), ensure_ascii=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
