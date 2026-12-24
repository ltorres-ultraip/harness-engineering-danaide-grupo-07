"""T05: permiso común de lectura; detalle/listado/búsqueda quedan para T07–T13."""

import pytest

from t04_support import ROLES, assert_identity, bearer
from t05_support import permission_dependency


@pytest.mark.parametrize("role", ROLES)
def test_r04_all_roles_can_read(monkeypatch, role):
    record, permission = permission_dependency(monkeypatch, role, "read")

    actual = permission(authorization=bearer(record))

    assert_identity(actual, record)
