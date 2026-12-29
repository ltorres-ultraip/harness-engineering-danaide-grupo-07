"""Entradas del verificador y del hook de Codex en Bash sobre Linux."""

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
        (self.root / 'specs/trazabilidad.toml').write_text(
            'version = 1\n[historias."MDA-2"]\nrutas = ["tests/test_demo.py"]\n',
            encoding='utf-8',
        )

    def test_entrada_del_verificador_conserva_el_backlog(self):
        (self.root / 'tests').mkdir()
        (self.root / 'tests/test_demo.py').write_text(
            'def test_r1_r2_ok(): assert True\n', encoding='utf-8',
        )
        anterior = self.backlog.read_bytes()
        script = ROOT / '.agents/skills/cerrar-fase/verificar_cierre.py'
        result = subprocess.run([sys.executable, str(script), '--check'],
                                cwd=self.root, capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('R1, R2', result.stdout)
        self.assertEqual(self.backlog.read_bytes(), anterior)

    def test_comando_del_hook_en_bash_con_ruta_con_espacios(self):
        runtime = self.root / 'runtime'
        subprocess.run([sys.executable, '-m', 'venv', '--without-pip', str(runtime)], check=True)
        entorno = os.environ.copy()
        carpeta = runtime / 'bin'
        entorno['PATH'] = str(carpeta) + os.pathsep + entorno['PATH']
        entorno['PYTHONIOENCODING'] = 'utf-8'
        script = self.root / 'scripts/hooks/spec_primero.py'
        script.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / 'scripts/hooks/spec_primero.py', script)
        codex = json.loads((ROOT / '.codex/hooks.json').read_text())['hooks']['PreToolUse'][0]['hooks'][0]
        for cwd in [self.root, self.root / 'scripts']:
            for rama, esperado in [('main', 'deny'), ('MDA-2-prueba', 'allow')]:
                with self.subTest(cwd=cwd, rama=rama):
                    subprocess.run(['git', '-C', str(self.root), 'symbolic-ref', 'HEAD', f'refs/heads/{rama}'], check=True)
                    ruta = 'app/main.py' if cwd == self.root else '../app/main.py'
                    evento = {'cwd': str(cwd), 'tool_input': {
                        'command': f'*** Begin Patch\n*** Add File: {ruta}\n+demo\n*** End Patch',
                    }}
                    result = subprocess.run(['bash', '-c', codex['command']],
                                            input=json.dumps(evento), cwd=cwd, env=entorno,
                                            capture_output=True, text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 0, result.stderr)
                    salida = json.loads(result.stdout)
                    permiso = salida.get('hookSpecificOutput', {}).get('permissionDecision', 'allow')
                    self.assertEqual(permiso, esperado)


if __name__ == '__main__':
    unittest.main()
