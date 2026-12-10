"""T05: permiso de creación; no crea ni persiste tickets de T06."""

import pytest

from t04_support import assert_identity, bearer
from t05_support import permission_dependency


@pytest.mark.parametrize("role", ["soporte y producto", "ingeniería"])
def test_r03_support_and_engineering_can_create(monkeypatch, role):
    record, permission = permission_dependency(monkeypatch, role, "create")

    actual = permission(authorization=bearer(record))

    assert_identity(actual, record)
