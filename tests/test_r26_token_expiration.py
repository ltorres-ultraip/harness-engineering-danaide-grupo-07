"""T04: vencimiento preciso de credenciales, independiente del minuto del ticket."""

from datetime import timedelta, timezone

import pytest

from t04_support import (
    EXPIRES_AT, ISSUED_AT, ControlledClock, assert_identity, assert_unauthorized,
    bearer, configure, identity_record, load_auth,
)


def test_r26_token_is_valid_one_microsecond_before_24_hours(monkeypatch):
    record = identity_record()
    configure(monkeypatch, [record])
    auth = load_auth(ControlledClock(EXPIRES_AT - timedelta(microseconds=1)))

    assert_identity(auth.authenticate(bearer(record)), record)


@pytest.mark.parametrize(
    "after", [timedelta(0), timedelta(microseconds=1), timedelta(days=1)],
    ids=["exactly-24-hours", "one-microsecond-after", "one-day-after"],
)
def test_r26_r01_token_is_rejected_at_or_after_24_hours(monkeypatch, after):
    record = identity_record()
    configure(monkeypatch, [record])
    auth = load_auth(ControlledClock(EXPIRES_AT + after))

    assert_unauthorized(auth, bearer(record))


@pytest.mark.parametrize("expired", [False, True], ids=["before", "at-expiry"])
def test_r26_compares_instants_with_a_clock_in_another_timezone(monkeypatch, expired):
    record = identity_record()
    configure(monkeypatch, [record])
    now = EXPIRES_AT if expired else EXPIRES_AT - timedelta(microseconds=1)
    auth = load_auth(ControlledClock(now.astimezone(timezone.utc)))

    if expired:
        assert_unauthorized(auth, bearer(record))
    else:
        assert_identity(auth.authenticate(bearer(record)), record)


def test_r26_configured_expiry_from_issuance_is_respected(monkeypatch):
    # Otro plazo configurado al emitir: el resolvedor no emite ni renueva tokens.
    expiry = ISSUED_AT + timedelta(hours=12)
    record = identity_record(expires_at=expiry)
    configure(monkeypatch, [record], ttl="12")
    clock = ControlledClock(expiry - timedelta(microseconds=1))
    auth = load_auth(clock)
    assert_identity(auth.authenticate(bearer(record)), record)

    clock.now = expiry

    assert_unauthorized(auth, bearer(record))
