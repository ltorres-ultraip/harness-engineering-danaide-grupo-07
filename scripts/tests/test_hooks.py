"""Regla de edición por fase para eventos nativos de Codex sobre Linux."""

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

    def correr(self, entrada):
        result = subprocess.run([sys.executable, str(SCRIPT), '--agente', 'codex'],
                                input=entrada, cwd=self.root, capture_output=True,
                                text=True, encoding='utf-8', check=True)
        return json.loads(result.stdout)

    def permiso(self, salida):
        return salida.get('hookSpecificOutput', {}).get('permissionDecision', 'allow')

    def evento(self, ruta):
        return {'tool_name': 'apply_patch', 'cwd': str(self.root), 'tool_input': {
            'command': f'*** Begin Patch\n*** Add File: {ruta}\n+ejemplo\n*** End Patch',
        }}

    def test_codex_bloquea_aplicacion_en_main(self):
        for ruta in ['app/main.py', str(self.root / 'app/main.py')]:
            with self.subTest(ruta=ruta):
                salida = self.correr(json.dumps(self.evento(ruta)))
                self.assertEqual(self.permiso(salida), 'deny')
                self.assertFalse((self.root / 'app/main.py').exists())

    def test_codex_permite_fase_con_spec(self):
        subprocess.run(['git', '-C', str(self.root), 'switch', '-c', 'MDA-1-tickets'], check=True,
                       capture_output=True)
        path = self.root / 'specs/001/spec.md'
        path.parent.mkdir(parents=True)
        path.write_text('# MDA-1\r\n', encoding='utf-8-sig')
        self.assertEqual(self.permiso(self.correr(
            json.dumps(self.evento('app/main.py')),
        )), 'allow')

    def test_no_basta_una_mencion_a_otra_fase(self):
        subprocess.run(['git', '-C', str(self.root), 'switch', '-c', 'MDA-2-respuestas'],
                       check=True, capture_output=True)
        path = self.root / 'specs/001/spec.md'
        path.parent.mkdir(parents=True)
        path.write_text('# MDA-1\n\n\n\n\nFuera de alcance: MDA-2\n', encoding='utf-8')
        self.assertEqual(self.permiso(self.correr(
            json.dumps(self.evento('app/main.py')),
        )), 'deny')

    def test_harness_y_documentacion_permitidos(self):
        for ruta in ['.agents/skills/demo/script.py', '.codex/hooks.json', 'docs/guía.md',
                     'scripts/hooks/spec_primero.py']:
            with self.subTest(ruta=ruta):
                self.assertEqual(self.permiso(self.correr(
                    json.dumps(self.evento(ruta)),
                )), 'allow')

    def test_error_de_entrada_conserva_fallo_abierto(self):
        self.assertEqual(self.permiso(self.correr('{roto')), 'allow')

    def test_patch_codex_extrae_origen_y_destino_de_renombrado(self):
        entrada = {'tool_input': {'command': '*** Begin Patch\n*** Update File: docs/guía.md\n'
                                  '*** Move to: app/main.py\n*** End Patch'}}
        self.assertEqual(hook.rutas_del_evento(entrada), ['docs/guía.md', 'app/main.py'])
        self.assertFalse(hook.decidir(hook.rutas_del_evento(entrada), self.root, self.root, 'main')[0])

    def test_evento_codex_con_json_serializado(self):
        entrada = self.evento('app/main.py')
        entrada['tool_input'] = json.dumps(entrada['tool_input'])
        self.assertEqual(hook.rutas_del_evento(entrada), ['app/main.py'])

    def test_eventos_de_edicion_de_codex_bloquean_aplicacion_en_main(self):
        for herramienta in ['Edit', 'Write']:
            with self.subTest(herramienta=herramienta):
                entrada = {'tool_name': herramienta, 'cwd': str(self.root),
                           'tool_input': {'file_path': 'app/main.py'}}
                self.assertEqual(self.permiso(self.correr(json.dumps(entrada))), 'deny')

    def test_patch_con_crlf_conserva_la_ruta(self):
        entrada = {'tool_input': {'command': '*** Begin Patch\r\n*** Add File: docs/guía.md\r\n'
                                  '+ejemplo\r\n*** End Patch'}}
        rutas = hook.rutas_del_evento(entrada)
        self.assertEqual(rutas, ['docs/guía.md'])
        self.assertTrue(hook.decidir(rutas, self.root, self.root, 'main')[0])


if __name__ == '__main__':
    unittest.main()
