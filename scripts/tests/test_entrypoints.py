"""Comandos reales del shell del host y compatibilidad con las rutas anteriores."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class EntradasTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='equipo con espacios ñ-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(['git', 'init', '-q', '-b', 'MDA-2-prueba', str(self.root)], check=True)
        spec = self.root / 'specs/002/spec.md'
        spec.parent.mkdir(parents=True)
        spec.write_text('# MDA-2\n- **R1.** Uno\n- **R2.** Dos\n', encoding='utf-8')
        self.backlog = self.root / 'specs/backlog.md'
        self.backlog.write_bytes(b'- [ ] MDA-2 Prueba\r\n')

    def test_entrada_anterior_y_compartida_ejecutan_la_misma_verificacion(self):
        (self.root / 'tests').mkdir()
        (self.root / 'tests/test_demo.py').write_text(
            'def test_r1_r2_ok(): assert True\n', encoding='utf-8',
        )
        anterior = self.backlog.read_bytes()
        for path in ['.cursor/skills/cerrar-fase/verificar_cierre.py',
                     '.agents/skills/cerrar-fase/verificar_cierre.py']:
            with self.subTest(entrada=path):
                result = subprocess.run([sys.executable, str(ROOT / path), '--check'],
                                        cwd=self.root, capture_output=True, text=True, encoding='utf-8')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('R1, R2', result.stdout)
                self.assertEqual(self.backlog.read_bytes(), anterior)

    def test_comandos_de_hooks_en_shell_nativo_con_ruta_con_espacios(self):
        shell = 'pwsh' if os.name == 'nt' else 'bash'
        if not shutil.which(shell):
            self.skipTest(f'No está instalado {shell}; pendiente de ese entorno')
        runtime = self.root / 'runtime'
        subprocess.run([sys.executable, '-m', 'venv', '--without-pip', str(runtime)], check=True)
        entorno = os.environ.copy()
        carpeta = runtime / ('Scripts' if os.name == 'nt' else 'bin')
        entorno['PATH'] = str(carpeta) + os.pathsep + entorno['PATH']
        entorno['PYTHONIOENCODING'] = 'utf-8'
        script = self.root / 'scripts/hooks/spec_primero.py'
        script.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / 'scripts/hooks/spec_primero.py', script)
        cursor = json.loads((ROOT / '.cursor/hooks.json').read_text())['hooks']['preToolUse'][0]['command']
        codex = json.loads((ROOT / '.codex/hooks.json').read_text())['hooks']['PreToolUse'][0]['hooks'][0]
        codex = codex['commandWindows' if os.name == 'nt' else 'command']
        for agente, comando in [('cursor', cursor), ('codex', codex)]:
            for rama, esperado in [('main', 'deny'), ('MDA-2-prueba', 'allow')]:
                with self.subTest(agente=agente, shell=shell, rama=rama):
                    subprocess.run(['git', '-C', str(self.root), 'symbolic-ref', 'HEAD', f'refs/heads/{rama}'], check=True)
                    evento = {'cwd': str(self.root), 'tool_input': (
                        {'file_path': r'app\main.py'} if agente == 'cursor' else
                        {'command': '*** Begin Patch\n*** Add File: app/main.py\n+demo\n*** End Patch'}
                    )}
                    args = [shell, '-NoProfile', '-Command', comando] if shell == 'pwsh' else [shell, '-c', comando]
                    result = subprocess.run(args, input=json.dumps(evento), cwd=self.root, env=entorno,
                                            capture_output=True, text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 0, result.stderr)
                    salida = json.loads(result.stdout)
                    permiso = (salida['permission'] if agente == 'cursor' else
                               salida.get('hookSpecificOutput', {}).get('permissionDecision', 'allow'))
                    self.assertEqual(permiso, esperado)


if __name__ == '__main__':
    unittest.main()
