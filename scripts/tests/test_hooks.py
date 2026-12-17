"""La misma regla para eventos nativos de Cursor/Codex y rutas Windows/Linux."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'scripts/hooks/spec_primero.py'
spec = importlib.util.spec_from_file_location('spec_primero', SCRIPT)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


class HooksTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='repo con espacios ñ-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.root)], check=True)

    def correr(self, agente, entrada):
        result = subprocess.run([sys.executable, str(SCRIPT), '--agente', agente],
                                input=entrada, cwd=self.root, capture_output=True,
                                text=True, encoding='utf-8', check=True)
        return json.loads(result.stdout)

    def permiso(self, salida, agente):
        if agente == 'cursor':
            return salida['permission']
        return salida.get('hookSpecificOutput', {}).get('permissionDecision', 'allow')

    def evento(self, agente, ruta):
        if agente == 'cursor':
            return {'tool_name': 'Write', 'cwd': str(self.root), 'tool_input': {'file_path': ruta}}
        return {'tool_name': 'apply_patch', 'cwd': str(self.root), 'tool_input': {
            'command': f'*** Begin Patch\n*** Add File: {ruta}\n+ejemplo\n*** End Patch',
        }}

    def test_ambas_ia_bloquean_aplicacion_en_main(self):
        for agente in ['cursor', 'codex']:
            for ruta in ['app/main.py', r'app\main.py']:
                with self.subTest(agente=agente, ruta=ruta):
                    salida = self.correr(agente, json.dumps(self.evento(agente, ruta)))
                    self.assertEqual(self.permiso(salida, agente), 'deny')
                    self.assertFalse((self.root / 'app/main.py').exists())

    def test_ambas_ia_permiten_fase_con_spec(self):
        subprocess.run(['git', '-C', str(self.root), 'switch', '-c', 'MDA-1-tickets'], check=True,
                       capture_output=True)
        path = self.root / 'specs/001/spec.md'
        path.parent.mkdir(parents=True)
        path.write_text('# MDA-1\r\n', encoding='utf-8-sig')
        for agente in ['cursor', 'codex']:
            with self.subTest(agente=agente):
                self.assertEqual(self.permiso(self.correr(
                    agente, json.dumps(self.evento(agente, 'app/main.py')),
                ), agente), 'allow')

    def test_no_basta_una_mencion_a_otra_fase(self):
        subprocess.run(['git', '-C', str(self.root), 'switch', '-c', 'MDA-2-respuestas'],
                       check=True, capture_output=True)
        path = self.root / 'specs/001/spec.md'
        path.parent.mkdir(parents=True)
        path.write_text('# MDA-1\n\n\n\n\nFuera de alcance: MDA-2\n', encoding='utf-8')
        for agente in ['cursor', 'codex']:
            with self.subTest(agente=agente):
                self.assertEqual(self.permiso(self.correr(
                    agente, json.dumps(self.evento(agente, 'app/main.py')),
                ), agente), 'deny')

    def test_harness_y_documentacion_permitidos(self):
        for agente in ['cursor', 'codex']:
            for ruta in ['.agents/skills/demo/script.py', r'.codex\hooks.json', 'docs/guía.md',
                         'scripts/hooks/spec_primero.py', '.cursor/hooks.json']:
                with self.subTest(agente=agente, ruta=ruta):
                    self.assertEqual(self.permiso(self.correr(
                        agente, json.dumps(self.evento(agente, ruta)),
                    ), agente), 'allow')

    def test_error_de_entrada_conserva_fallo_abierto(self):
        for agente in ['cursor', 'codex']:
            with self.subTest(agente=agente):
                self.assertEqual(self.permiso(self.correr(agente, '{roto'), agente), 'allow')

    def test_windows_absoluto_y_relativo_sin_depender_del_host(self):
        for ruta in [r'C:\equipo ñ\repo\app\main.py', r'app\main.py', 'app/main.py']:
            with self.subTest(ruta=ruta):
                self.assertEqual(hook.relativa(ruta, r'C:\equipo ñ\repo'), 'app/main.py')
        self.assertEqual(hook.relativa(r'.agents\skills\demo\..\demo\script.py', r'C:\repo'),
                         '.agents/skills/demo/script.py')

    def test_patch_codex_extrae_origen_y_destino_de_renombrado(self):
        entrada = {'tool_input': {'command': '*** Begin Patch\n*** Update File: docs/guía.md\n'
                                  '*** Move to: app/main.py\n*** End Patch'}}
        self.assertEqual(hook.rutas_del_evento(entrada), ['docs/guía.md', 'app/main.py'])
        self.assertFalse(hook.decidir(hook.rutas_del_evento(entrada), self.root, self.root, 'main')[0])

    def test_evento_cursor_con_json_serializado(self):
        entrada = {'tool_input': json.dumps({'file_path': r'app\main.py'})}
        self.assertEqual(hook.rutas_del_evento(entrada), [r'app\main.py'])

    def test_patch_con_crlf_conserva_la_ruta(self):
        entrada = {'tool_input': {'command': '*** Begin Patch\r\n*** Add File: docs/guía.md\r\n'
                                  '+ejemplo\r\n*** End Patch'}}
        rutas = hook.rutas_del_evento(entrada)
        self.assertEqual(rutas, ['docs/guía.md'])
        self.assertTrue(hook.decidir(rutas, self.root, self.root, 'main')[0])


if __name__ == '__main__':
    unittest.main()
