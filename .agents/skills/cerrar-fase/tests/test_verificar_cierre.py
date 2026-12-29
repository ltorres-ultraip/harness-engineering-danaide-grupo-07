"""Verificación de fase sin marcado del backlog; requiere pytest en el Python activo."""
import importlib.util
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'verificar_cierre.py'


class CierreTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='prueba-cierre-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(['git', 'init', '-q', '-b', 'MDA-2-prueba', str(self.root)], check=True)
        (self.root / 'specs' / '002').mkdir(parents=True)
        self.spec = self.root / 'specs' / '002' / 'spec.md'
        self.spec.write_text('# MDA-2\n- **R1.** Uno\n- **R2.** Dos\n', encoding='utf-8')
        self.backlog = self.root / 'specs' / 'backlog.md'
        self.backlog.write_text('- [ ] [MDA-2](x) Ensayo\n', encoding='utf-8')
        (self.root / 'specs/trazabilidad.toml').write_text(
            'version = 1\n[historias."MDA-2"]\nrutas = ["tests/test_demo.py"]\n',
            encoding='utf-8',
        )

    def verificar(self, test_code, expected, *args):
        if test_code is not None:
            (self.root / 'tests').mkdir(exist_ok=True)
            (self.root / 'tests' / 'test_demo.py').write_text(test_code, encoding='utf-8')
        anterior = self.backlog.read_bytes() if self.backlog.exists() else None
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root, capture_output=True)
        self.assertEqual(result.returncode == 0, expected, result.stderr.decode(errors='replace'))
        posterior = self.backlog.read_bytes() if self.backlog.exists() else None
        self.assertEqual(posterior, anterior, 'La verificación no debe escribir el backlog')
        self.salida = result.stdout.decode(errors='replace')
        return result.stderr.decode(errors='replace')

    def test_sin_tests(self):
        self.verificar(None, False)

    def test_criterio_sin_test(self):
        self.verificar('def test_r1_ok(): assert True\n', False)

    def test_falla(self):
        self.verificar('def test_r1_ok(): assert True\ndef test_r2_error(): assert False\n', False)

    def test_omitido(self):
        self.verificar('import pytest\ndef test_r1_ok(): assert True\n@pytest.mark.skip(reason="no")\ndef test_r2_skip(): pass\n', False)

    def test_aprobados(self):
        self.verificar('def test_r1_ok(): assert True\ndef test_r2_ok(): assert True\n', True)

    def test_criterio_duplicado(self):
        self.spec.write_text('# MDA-2\n- **R1.** Uno\n- **R1.** Otro\n', encoding='utf-8')
        self.verificar('def test_r1_ok(): assert True\n', False)

    def test_criterio_duplicado_con_ceros_iniciales(self):
        for primero, segundo in [('R1', 'R01'), ('R01', 'R001'), ('R01', 'R1')]:
            with self.subTest(primero=primero, segundo=segundo):
                self.spec.write_text(
                    f'# MDA-2\n- **{primero}.** Uno\n- **{segundo}.** Otro\n',
                    encoding='utf-8',
                )
                salida = self.verificar('def test_r1_ok(): assert True\n', False)
                self.assertIn('identificadores repetidos', salida)

    def test_criterios_distintos_con_ceros_iniciales(self):
        self.spec.write_text('# MDA-2\n- **R01.** Uno\n- **R02.** Dos\n', encoding='utf-8')
        self.verificar('def test_r1_r2_ok(): assert True\n', True)
        self.assertIn('R1, R2', self.salida)

    def test_formatos_de_criterio(self):
        aprobados = 'def test_r1_ok(): assert True\ndef test_r2_ok(): assert True\n'
        formatos = [
            '- R1. Uno\n- R2. Dos\n',
            '- **R1. Creación:** uno\n- **R2. Consulta:** dos\n',
            '- **R1 — H4:** uno\n- **R2 — H5:** dos\n',
            'R1. Uno\nR2. Dos\n\nR1 corresponde a crear y R2 a consultar.\n',
        ]
        for formato in formatos:
            with self.subTest(formato=formato):
                self.spec.write_text('# MDA-2\n' + formato, encoding='utf-8')
                self.backlog.write_text('- [ ] [MDA-2](x) Ensayo\n', encoding='utf-8')
                self.verificar(aprobados, True)

    def test_sin_tests_lista_criterios(self):
        salida = self.verificar(None, False)
        self.assertIn('R1, R2', salida)

    def test_tests_que_no_corren_listan_criterios(self):
        salida = self.verificar('import modulo_que_no_existe\ndef test_r1_ok(): assert True\n', False)
        self.assertIn('con test por nombre: R1', salida)
        self.assertIn('sin test: R2', salida)

    def test_nombre_compuesto_acredita_todos_sus_criterios(self):
        for prefijo in ('r1_r2', 'r01_r02', 'R01_R02'):
            with self.subTest(prefijo=prefijo):
                self.backlog.write_text('- [ ] [MDA-2](x) Ensayo\n', encoding='utf-8')
                self.verificar(f'def test_{prefijo}_compartido(): assert True\n', True)

    def test_nombre_compuesto_parametrizado(self):
        self.verificar(
            'import pytest\n'
            '@pytest.mark.parametrize("valor", [1, 2])\n'
            'def test_r1_r2_compartido(valor): assert valor > 0\n', True)

    def test_id_en_parametro_no_acredita_otro_criterio(self):
        self.spec.write_text('# MDA-2\n- **R1.** Uno\n- **R2.** Dos\n- **R3.** Tres\n',
                             encoding='utf-8')
        salida = self.verificar(
            'import pytest\n'
            '@pytest.mark.parametrize("valor", [1], ids=["caso_r3"])\n'
            'def test_r1_r2_compartido(valor): assert valor > 0\n', False)
        self.assertIn('sin test aprobado: R3', salida)

    def test_nombre_compuesto_no_oculta_un_criterio_faltante(self):
        self.spec.write_text('# MDA-2\n- **R1.** Uno\n- **R2.** Dos\n- **R3.** Tres\n',
                             encoding='utf-8')
        salida = self.verificar('def test_r1_r2_compartido(): assert True\n', False)
        self.assertIn('sin test aprobado: R3', salida)

    def test_id_en_descripcion_no_acredita_otro_criterio(self):
        salida = self.verificar('def test_r1_rechaza_texto_r2_en_payload(): assert True\n', False)
        self.assertIn('sin test aprobado: R2', salida)

    def test_nombre_compuesto_fallido_no_cierra(self):
        self.verificar('def test_r1_r2_compartido(): assert False\n', False)

    def test_nombre_compuesto_omitido_no_cierra(self):
        salida = self.verificar(
            'import pytest\n@pytest.mark.skip(reason="caso sintético")\n'
            'def test_r1_r2_compartido(): pass\n', False)
        self.assertIn('sin test aprobado: R1, R2', salida)

    def test_error_de_coleccion_lista_todos_los_ids_compuestos(self):
        salida = self.verificar(
            'import modulo_que_no_existe\ndef test_r1_r2_compartido(): assert True\n', False)
        self.assertIn('con test por nombre: R1, R2', salida)
        self.assertIn('sin test: ninguno', salida)

    def test_check_explicito_tampoco_marca_el_backlog(self):
        self.verificar('def test_r1_r2_ok(): assert True\n', True, '--check')

    def test_varios_criterios_en_una_prueba_aprobada(self):
        self.verificar('def test_r1_r2_ok(): assert True\n', True)
        self.assertIn('R1, R2', self.salida)

    def test_varios_criterios_en_una_prueba_fallida_no_se_acreditan(self):
        self.verificar('def test_r1_r2_error(): assert False\n', False)

    def test_varios_criterios_en_una_prueba_omitida_no_se_acreditan(self):
        self.verificar(
            'import pytest\n@pytest.mark.skip(reason="no")\ndef test_r1_r2_skip(): pass\n', False,
        )

    def test_valores_parametrizados_no_acreditan_criterios(self):
        salida = self.verificar(
            'import pytest\n@pytest.mark.parametrize("valor", [1], ids=["r2"])\n'
            'def test_r1_ok(valor): assert valor == 1\n', False,
        )
        self.assertIn('sin test aprobado: R2', salida)

    def test_comentarios_y_cadenas_no_cuentan_como_funciones(self):
        salida = self.verificar(
            '# def test_r2_falso(): pass\n'
            'texto = "def test_r2_otro_falso(): pass"\n'
            'def test_r1_ok(): assert True\n', False,
        )
        self.assertIn('sin test: R2', salida)

    def test_configuracion_por_defecto_no_excluye_postgres_ni_compose(self):
        (self.root / 'pytest.ini').write_text(
            '[pytest]\naddopts = -m "not postgres and not compose"\n'
            'markers =\n    postgres: prueba sintética\n    compose: prueba sintética\n',
            encoding='utf-8',
        )
        # Solo se comprueba la selección; estos tests sintéticos no usan Docker ni una base.
        self.verificar(
            'import pytest\n@pytest.mark.postgres\ndef test_r1_ok(): assert True\n'
            '@pytest.mark.compose\ndef test_r2_ok(): assert True\n', True,
        )
        self.assertIn('completo', self.salida)

    def test_perfil_sqlite_se_informa_como_parcial(self):
        (self.root / 'pytest.ini').write_text(
            '[pytest]\nmarkers =\n    postgres: prueba sintética\n', encoding='utf-8',
        )
        self.verificar(
            'import pytest\ndef test_r1_r2_ok(): assert True\n'
            '@pytest.mark.postgres\ndef test_no_sqlite(): assert False\n',
            True, '--perfil', 'sqlite',
        )
        self.assertIn('parcial', self.salida.lower())

    def test_no_se_puede_presentar_como_completo_un_resultado_con_omisiones(self):
        self.verificar(
            'import pytest\ndef test_r1_r2_ok(): assert True\n'
            '@pytest.mark.skip(reason="no")\ndef test_infraestructura(): pass\n', False,
        )

    def test_backlog_ya_marcado_se_verifica_sin_reescribir(self):
        self.backlog.write_bytes(b'- [x] [MDA-2](x) Ensayo\r\n')
        self.verificar('def test_r1_r2_ok(): assert True\n', True)

    def test_backlog_inexistente(self):
        self.backlog.unlink()
        salida = self.verificar('def test_r1_r2_ok(): assert True\n', False)
        self.assertIn('falta specs/backlog.md', salida)

    def test_fase_ausente_en_backlog(self):
        self.backlog.write_text('- [ ] MDA-3 Otra\n', encoding='utf-8')
        self.verificar('def test_r1_r2_ok(): assert True\n', False)

    def test_error_de_sintaxis_se_informa_sin_traceback(self):
        salida = self.verificar('def test_r1_roto(:\n', False)
        self.assertNotIn('Traceback', salida)
        self.assertIn('test_demo.py', salida)

    def test_pytest_addopts_no_puede_filtrar_el_perfil_completo(self):
        with patch.dict('os.environ', {'PYTEST_ADDOPTS': '-k test_r1_ok'}):
            self.verificar('def test_r1_ok(): assert True\ndef test_r2_ok(): assert False\n', False)

    def test_reportes_ausentes_invalidos_o_sin_casos(self):
        module_spec = importlib.util.spec_from_file_location('verificador', SCRIPT)
        verificador = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(verificador)
        codigo = (
            'import pathlib,sys; '
            'p=pathlib.Path(next(a.split("=",1)[1] for a in sys.argv if a.startswith("--junitxml="))); '
            'contenido=sys.argv[1]; '
            'p.write_text(contenido) if contenido != "ausente" else None'
        )
        for contenido in ['ausente', '{roto', '<testsuites/>']:
            with self.subTest(reporte=contenido):
                anterior = self.backlog.read_bytes()
                stderr = io.StringIO()
                with (
                    patch.object(verificador.Path, 'cwd', return_value=self.root),
                    patch.object(verificador, 'COMANDO_TESTS', [sys.executable, '-c', codigo, contenido]),
                    patch.object(sys, 'argv', [str(SCRIPT)]),
                    patch('sys.stdout', new=io.StringIO()),
                    patch('sys.stderr', new=stderr),
                ):
                    (self.root / 'tests').mkdir(exist_ok=True)
                    (self.root / 'tests' / 'test_demo.py').write_text(
                        'def test_r1_r2_ok(): assert True\n', encoding='utf-8',
                    )
                    self.assertEqual(verificador.main(), 1)
                self.assertEqual(self.backlog.read_bytes(), anterior)
                self.assertNotIn('Traceback', stderr.getvalue())

    def test_rutas_con_espacios_y_acentos(self):
        with tempfile.TemporaryDirectory(prefix='harness con espacios ñ-') as tmp:
            script = Path(tmp) / '.agents/skills/cerrar-fase/verificador portátil.py'
            script.parent.mkdir(parents=True)
            shutil.copyfile(SCRIPT, script)
            compartido = Path(tmp) / 'scripts/trazabilidad_historias.py'
            compartido.parent.mkdir()
            shutil.copyfile(SCRIPT.parents[3] / 'scripts/trazabilidad_historias.py', compartido)
            with patch.dict(globals(), {'SCRIPT': script}):
                self.verificar('def test_r1_r2_ok(): assert "descripción" == "descripción"\n', True)

    def test_utf8_con_bom_y_crlf_conserva_los_bytes_del_backlog(self):
        self.spec.write_bytes(b'\xef\xbb\xbf# MDA-2\r\n- **R1.** Uno\r\n- **R2.** Dos\r\n')
        self.backlog.write_bytes(b'\xef\xbb\xbf- [ ] [MDA-2](x) Ensayo\r\n')
        (self.root / 'tests').mkdir()
        (self.root / 'tests/test_demo.py').write_bytes(
            b'\xef\xbb\xbfdef test_r1_r2_ok(): assert True\r\n',
        )
        self.verificar(None, True)

    def test_salida_utf8_aunque_el_entorno_use_cp1252(self):
        with patch.dict('os.environ', {'PYTHONIOENCODING': 'cp1252'}):
            self.verificar('def test_r1_r2_ok(): assert True\n', True)
        self.assertIn('verificación satisfactoria', self.salida.lower())


if __name__ == '__main__':
    unittest.main()
