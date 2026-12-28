"""Contrato de IDs de T16 en archivos y funciones, compartido con el verificador."""

import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(params=[
    ('tests/test_t16_traceability.py', 'acceptance_ids'),
    ('.agents/skills/cerrar-fase/verificar_cierre.py', 'ids_del_test'),
    ('gates/trazabilidad.py', 'ids_del_test'),
], ids=['t16', 'cierre', 'gate'])
def parser(request):
    path, function = request.param
    spec = importlib.util.spec_from_file_location('parser_contract', ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, function)


@pytest.mark.parametrize(('name', 'expected'), [
    ('test_r13_r19_r20_paginacion', {13, 19, 20}),
    ('test_R1_R2_caso', {1, 2}),
    ('test_r001_r02_caso', {1, 2}),
    ('test_R01_R002_caso', {1, 2}),
    ('test_r1_r2', {1, 2}),
    ('test_r1_rechaza_texto_r2_en_payload', {1}),
    ('test_r1_r2_descripcion_r3', {1, 2}),
    ('test_r1_caso[r2]', {1}),
    ('test_r1[r2]', {1}),
    ('test_caso_r1_r2', set()),
    ('caso_r1_r2', set()),
    ('r1_r2', set()),
    ('TEST_r1_r2', set()),
    ('test_r1extra_r2', set()),
    ('test__r1', set()),
    ('test_r1__r2', {1}),
    ('', set()),
])
def test_parsers_respect_explicit_prefix_contract(parser, name, expected):
    assert parser(name) == expected


@pytest.fixture
def traceability(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location(
        't16_traceability', ROOT / 'tests/test_t16_traceability.py',
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, 'ROOT', tmp_path)
    specs = tmp_path / 'specs/001-tickets'
    specs.mkdir(parents=True)
    (specs / 'spec.md').write_text('- **R1 — Uno**\n- **R2 — Dos**\n', encoding='utf-8')
    (tmp_path / 'tests').mkdir()
    return module


@pytest.mark.parametrize(('filename', 'function', 'file_ids', 'test_ids'), [
    ('test_r1_r2_caso.py', 'test_r1_r2_caso', {1, 2}, {1, 2}),
    ('test_r1_r2_caso.py', 'test_r1_rechaza_texto_r2_en_payload', {1, 2}, {1}),
    ('test_r1_rechaza_texto_r2_en_payload.py', 'test_r1_r2_caso', {1}, {1, 2}),
    ('test_R01_R02_caso.py', 'test_R01_R02_caso', {1, 2}, {1, 2}),
    ('test_r01_r02_caso.py', 'test_r01_r02_caso', {1, 2}, {1, 2}),
    ('test_caso_r1_r2.py', 'test_caso_r1_r2', set(), set()),
])
def test_t16_respects_id_prefix_in_files_and_functions(
    traceability, filename, function, file_ids, test_ids,
):
    (traceability.ROOT / 'tests' / filename).write_text(
        f'def {function}():\n    pass\n', encoding='utf-8',
    )

    sources = traceability.acceptance_sources.__wrapped__()

    assert sources == ({1, 2}, [(filename, file_ids, test_ids)])
    for criterion in (1, 2):
        if criterion in file_ids & test_ids:
            traceability.test_t16_acceptance_is_identified_in_filename_and_test(
                sources, criterion,
            )
        else:
            with pytest.raises(AssertionError, match=f'R{criterion}:'):
                traceability.test_t16_acceptance_is_identified_in_filename_and_test(
                    sources, criterion,
                )
