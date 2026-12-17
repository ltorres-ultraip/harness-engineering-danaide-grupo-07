"""Diagnóstico reproducible de rutas del hook, sin cambios en el repo de trabajo."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

from hooks.spec_primero import es_libre, relativa


def inspeccionar(cwd):
    raiz = Path(subprocess.run(
        ['git', 'rev-parse', '--show-toplevel'], cwd=cwd,
        capture_output=True, text=True, encoding='utf-8', check=True,
    ).stdout.strip())
    return {
        'cwd': str(cwd),
        'cwd_resuelto': str(cwd.resolve()),
        'raiz_git': str(raiz),
        'raiz_git_resuelta': str(raiz.resolve()),
        'mismo_directorio': cwd.samefile(raiz),
        'rutas': [
            {'entrada': ruta, 'relativa': normalizada, 'libre': es_libre(normalizada)}
            for ruta in ['.agents/skills/demo/script.py', r'.codex\hooks.json',
                         'docs/guía.md', 'scripts/hooks/spec_primero.py',
                         '.cursor/hooks.json', 'app/main.py']
            for normalizada in [relativa(ruta, raiz, cwd)]
        ],
    }


def main():
    with tempfile.TemporaryDirectory(prefix='repo con espacios ñ-') as temp:
        cwd = Path(temp)
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(cwd)], check=True)
        informe = {
            'plataforma': sys.platform,
            'python': sys.version.split()[0],
            'repositorio': inspeccionar(Path.cwd()),
            'temporal': inspeccionar(cwd),
        }
        print(json.dumps(informe, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()
