"""Entrada de compatibilidad de Cursor para la regla compartida."""

from pathlib import Path
import runpy


if __name__ == '__main__':
    modulo = runpy.run_path(str(Path(__file__).resolve().parents[2] / 'scripts/hooks/spec_primero.py'))
    raise SystemExit(modulo['main'](agente='cursor'))
