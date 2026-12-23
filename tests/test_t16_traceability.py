"""T16: convención documental del plan; no acredita cobertura funcional de los R."""

import ast
from pathlib import Path
import re

import pytest


ROOT = Path(__file__).resolve().parents[1]


def acceptance_ids(name):
    """IDs consecutivos tras test_; autocontenido para ejecutarse en la imagen."""
    function = name.split('[', 1)[0]
    if not function.startswith('test_'):
        return set()
    ids = set()
    for part in function[5:].split('_'):
        match = re.fullmatch(r'r(\d+)', part, re.IGNORECASE)
        if match is None:
            break
        ids.add(int(match.group(1)))
    return ids


@pytest.fixture(scope="module")
def acceptance_sources():
    spec = (ROOT / "specs/001-tickets/spec.md").read_text(encoding="utf-8")
    specified = {int(value) for value in re.findall(r"^- \*\*R(\d+) —", spec, re.MULTILINE)}
    sources = []
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        test_ids = set()
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("test_"):
                    test_ids.update(acceptance_ids(node.name))
        sources.append((path.name, acceptance_ids(path.stem), test_ids))
    return specified, sources


@pytest.mark.parametrize("criterion", range(1, 30), ids=lambda value: f"R{value}")
def test_t16_acceptance_is_identified_in_filename_and_test(acceptance_sources, criterion):
    specified, sources = acceptance_sources
    assert criterion in specified, f"R{criterion}: falta el criterio en el spec"
    matching = [(name, test_ids) for name, file_ids, test_ids in sources
                if criterion in file_ids]
    assert matching, (
        f"R{criterion}: falta su identificador en un archivo tests/test_rNN_*.py; "
        "el plan exige trazabilidad también por nombre de archivo"
    )
    assert any(criterion in test_ids for _, test_ids in matching), (
        f"R{criterion}: los archivos identificados no contienen un test con ese ID: "
        f"{[name for name, _ in matching]}"
    )
