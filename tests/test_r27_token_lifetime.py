"""T04: las solicitudes y las recargas no alteran emisión ni vencimiento."""

from datetime import timedelta

from t04_support import (
    EXPIRES_AT, ISSUED_AT, ControlledClock, assert_identity, assert_unauthorized,
    bearer, configure, identity_record, load_auth,
)


def test_r27_repeated_use_does_not_extend_original_expiry(monkeypatch):
    record = identity_record()
    configure(monkeypatch, [record])
    clock = ControlledClock(ISSUED_AT)
    auth = load_auth(clock)

    for now in (ISSUED_AT, ISSUED_AT + timedelta(hours=12),
                EXPIRES_AT - timedelta(microseconds=1)):
        clock.now = now
        assert_identity(auth.authenticate(bearer(record)), record)

    clock.now = EXPIRES_AT

    assert_unauthorized(auth, bearer(record))


def test_r27_restart_preserves_original_dates_and_does_not_revoke_token(monkeypatch):
    record = identity_record()
    configure(monkeypatch, [record])
    clock = ControlledClock(ISSUED_AT + timedelta(hours=1))
    assert_identity(load_auth(clock).authenticate(bearer(record)), record)

    clock.now = EXPIRES_AT - timedelta(microseconds=1)
    restarted = load_auth(clock)
    assert_identity(restarted.authenticate(bearer(record)), record)
    clock.now = EXPIRES_AT

    assert_unauthorized(restarted, bearer(record))
    assert_unauthorized(load_auth(clock), bearer(record))


def test_r27_changed_ttl_on_restart_does_not_recalculate_existing_expiry(monkeypatch):
    record = identity_record()
    configure(monkeypatch, [record])
    clock = ControlledClock(ISSUED_AT + timedelta(hours=1))
    assert_identity(load_auth(clock).authenticate(bearer(record)), record)

    # Cambiar el TTL no convierte una credencial emitida por 24 h en una de 48 h.
    monkeypatch.setenv("AUTH_TOKEN_TTL_HOURS", "48")
    clock.now = EXPIRES_AT - timedelta(microseconds=1)
    restarted = load_auth(clock)
    assert_identity(restarted.authenticate(bearer(record)), record)
    clock.now = EXPIRES_AT

    assert_unauthorized(restarted, bearer(record))
    assert_unauthorized(load_auth(clock), bearer(record))
