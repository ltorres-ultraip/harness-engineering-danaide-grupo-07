"""Alias Windows: simula solo la resolución del SO; usa las decisiones reales del hook."""

import importlib.util
from pathlib import Path, PureWindowsPath
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('hook_rutas', ROOT / 'scripts/hooks/spec_primero.py')
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

LARGA = r'C:\Users\runneradmin\AppData\Local\Temp\repo con espacios ñ'
CORTA = r'C:\Users\RUNNER~1\AppData\Local\Temp\repo con espacios ñ'


def resolver_windows(ruta):
    """Contrato simulado del SO: el alias existente apunta al directorio largo."""
    return str(PureWindowsPath(ruta)).replace(r'C:\Users\RUNNER~1', r'C:\Users\runneradmin')


class RutasCanonicasTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(hook.sys, 'platform', 'win32'))
        self.enterContext(patch.object(hook.ntpath, 'realpath', side_effect=resolver_windows))

    def test_alias_windows_permite_harness_en_ambos_adaptadores(self):
        for raiz, cwd in [(LARGA, CORTA), (CORTA, LARGA)]:
            for ruta in ['.agents/skills/demo/script.py', r'.codex\hooks.json',
                         'scripts/hooks/spec_primero.py', '.cursor/hooks.json']:
                for entrada in [ruta, str(PureWindowsPath(cwd) / ruta)]:
                    for agente in ['cursor', 'codex']:
                        with self.subTest(raiz=raiz, entrada=entrada, agente=agente):
                            permitir, motivo = hook.decidir([entrada], raiz, cwd, 'main')
                            salida = hook.respuesta(permitir, motivo, agente)
                            permiso = (salida['permission'] if agente == 'cursor' else
                                       salida.get('hookSpecificOutput', {}).get('permissionDecision', 'allow'))
                            self.assertEqual(permiso, 'allow')

    def test_alias_windows_conserva_bloqueo_de_aplicacion(self):
        for ruta in ['app/main.py', str(PureWindowsPath(CORTA) / 'app/main.py'),
                     str(PureWindowsPath(LARGA) / 'app/main.py'),
                     '.agents/../app/main.py', r'C:\otro\scripts\main.py']:
            with self.subTest(ruta=ruta):
                permitir, motivo = hook.decidir([ruta], LARGA, CORTA, 'main')
                self.assertFalse(permitir)
                self.assertIn('no identifica una fase', motivo)

    def test_alias_windows_respeta_directorio_de_trabajo_anidado(self):
        cwd = str(PureWindowsPath(CORTA) / 'app')
        self.assertEqual(hook.relativa('../.agents/skills/demo.py', LARGA, cwd),
                         '.agents/skills/demo.py')
        self.assertEqual(hook.relativa('main.py', LARGA, cwd), 'app/main.py')

    def test_rutas_windows_sinteticas_siguen_funcionando_en_linux(self):
        with patch.object(hook.sys, 'platform', 'linux'), patch.object(
            hook.ntpath, 'realpath', side_effect=AssertionError('No consultar el SO Linux'),
        ):
            self.assertEqual(hook.relativa(r'.agents\skills\demo.py', LARGA),
                             '.agents/skills/demo.py')


if __name__ == '__main__':
    unittest.main()
