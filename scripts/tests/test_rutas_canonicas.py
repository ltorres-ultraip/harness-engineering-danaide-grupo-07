"""Resolución de rutas Linux: enlaces simbólicos, directorios anidados y escapes."""

import importlib.util
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('hook_rutas', ROOT / 'scripts/hooks/spec_primero.py')
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


class RutasCanonicasTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='rutas con espacios ñ-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'repo'
        self.root.mkdir()
        self.alias = self.root.with_name('alias')
        self.alias.symlink_to(self.root, target_is_directory=True)

    def test_alias_permite_harness_con_rutas_absolutas_y_relativas(self):
        for raiz, cwd in [(self.root, self.alias), (self.alias, self.root)]:
            for ruta in ['.agents/skills/demo/script.py', '.codex/hooks.json',
                         'scripts/hooks/spec_primero.py']:
                for entrada in [ruta, str(cwd / ruta)]:
                    with self.subTest(raiz=raiz, entrada=entrada):
                        permitir, _ = hook.decidir([entrada], raiz, cwd, 'main')
                        self.assertTrue(permitir)

    def test_rutas_de_aplicacion_y_fuera_del_repo_conservan_bloqueo(self):
        for ruta in ['app/main.py', str(self.alias / 'app/main.py'),
                     str(self.root / 'app/main.py'), '.agents/../app/main.py',
                     str(self.root.parent / 'otro/scripts/main.py')]:
            with self.subTest(ruta=ruta):
                permitir, motivo = hook.decidir([ruta], self.root, self.alias, 'main')
                self.assertFalse(permitir)
                self.assertIn('no identifica una fase', motivo)

    def test_alias_respeta_directorio_de_trabajo_anidado(self):
        cwd = self.alias / 'app'
        self.assertEqual(hook.relativa('../.agents/skills/demo.py', self.root, cwd),
                         '.agents/skills/demo.py')
        self.assertEqual(hook.relativa('main.py', self.root, cwd), 'app/main.py')

    def test_enlace_desde_harness_a_aplicacion_conserva_bloqueo(self):
        (self.root / '.agents').mkdir()
        (self.root / 'app').mkdir()
        (self.root / '.agents/enlace').symlink_to(self.root / 'app', target_is_directory=True)
        permitir, _ = hook.decidir(['.agents/enlace/main.py'], self.root, self.root, 'main')
        self.assertFalse(permitir)


if __name__ == '__main__':
    unittest.main()
