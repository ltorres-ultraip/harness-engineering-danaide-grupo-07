"""Entrada de compatibilidad; el único verificador vive en .agents/skills."""

from pathlib import Path
import runpy


if __name__ == '__main__':
    script = Path(__file__).resolve().parents[3] / '.agents/skills/cerrar-fase/verificar_cierre.py'
    runpy.run_path(str(script), run_name='__main__')
