"""T04: reemplazo manual y resolución del rol; los permisos corresponden a T05."""

from datetime import timedelta

import pytest

from t04_support import (
    EXPIRES_AT, ISSUED_AT, ROLES, ControlledClock, assert_identity,
    assert_unauthorized, bearer, configure, identity_record, load_auth,
)


@pytest.mark.parametrize("role", ROLES)
def test_r29_replacement_has_its_own_identity_role_and_lifetime(monkeypatch, role):
    old = identity_record("usuario-demo-01", role)
    configure(monkeypatch, [old])
    clock = ControlledClock(ISSUED_AT + timedelta(hours=1))
    original = load_auth(clock)
    assert_identity(original.authenticate(bearer(old)), old)

    replacement_issued = ISSUED_AT + timedelta(hours=12)
    replacement_expiry = replacement_issued + timedelta(hours=24)
    replacement = identity_record(
        old["identity"], role, issued_at=replacement_issued,
        expires_at=replacement_expiry,
    )
    configure(monkeypatch, [replacement])
    clock.now = replacement_issued
    assert_unauthorized(original, bearer(replacement))

    restarted = load_auth(clock)
    assert_unauthorized(restarted, bearer(old))
    assert_identity(restarted.authenticate(bearer(replacement)), replacement)

    # El vencimiento anterior no afecta a la nueva credencial.
    clock.now = EXPIRES_AT
    assert_identity(restarted.authenticate(bearer(replacement)), replacement)
    clock.now = replacement_expiry - timedelta(microseconds=1)
    assert_identity(restarted.authenticate(bearer(replacement)), replacement)
    clock.now = replacement_expiry
    assert_unauthorized(restarted, bearer(replacement))
