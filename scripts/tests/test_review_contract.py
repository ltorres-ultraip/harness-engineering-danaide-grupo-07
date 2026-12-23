"""Contrato del procedimiento y la salida de revisión, sin ejecutar el skill."""

from pathlib import Path

import pytest


SKILL = Path(__file__).resolve().parents[2] / '.agents/skills/revisar-cambios/SKILL.md'


@pytest.mark.parametrize('requirement', [
    'consumidores y entornos afectados',
    'empaquetado, Docker y CI',
    'cambio mínimo que restablezca el contrato',
    'hallazgo original y las regresiones',
    'incumplimientos demostrados de preferencias de refactorización',
    'verificaciones ejecutadas y pendientes',
])
def test_review_requires_correction_scope_and_evidence(requirement):
    content = ' '.join(SKILL.read_text(encoding='utf-8').split())
    assert requirement in content


def test_review_output_includes_validation_and_retains_read_only_limits():
    content = SKILL.read_text(encoding='utf-8')
    output = content.split('```')[1]
    assert 'Validación realizada y pendiente' in output
    assert 'No edites archivos' in content
    assert 'No atribuyas independencia' in content
