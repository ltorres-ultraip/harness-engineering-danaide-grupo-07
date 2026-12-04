"""T04: resolución de credenciales; la integración HTTP queda para T06–T09."""

from datetime import timedelta
import secrets

import pytest

from t04_support import (
    ISSUED_AT, ROLES, ControlledClock, assert_identity, assert_unauthorized,
    bearer, configure, identity_record, load_auth,
)


@pytest.mark.parametrize("role", ROLES)
def test_r01_valid_individual_token_resolves_the_configured_identity_and_role(
    monkeypatch, role
):
    records = [identity_record(f"usuario-demo-{index}", configured_role)
               for index, configured_role in enumerate(ROLES)]
    configure(monkeypatch, records)
    auth = load_auth(ControlledClock(ISSUED_AT + timedelta(hours=1)))
    record = next(record for record in records if record["role"] == role)

    actual = auth.authenticate(bearer(record))

    assert_identity(actual, record)


@pytest.mark.parametrize(
    "kind", ["absent", "empty", "unknown", "no-scheme", "wrong-scheme", "no-token"],
)
def test_r01_missing_invalid_or_malformed_credentials_are_rejected(monkeypatch, kind):
    record = identity_record()
    configure(monkeypatch, [record])
    auth = load_auth(ControlledClock(ISSUED_AT + timedelta(hours=1)))
    authorization = {
        "absent": None,
        "empty": "",
        "unknown": f"Bearer {secrets.token_urlsafe(32)}",
        "no-scheme": record["token"],
        "wrong-scheme": f"Basic {record['token']}",
        "no-token": "Bearer ",
    }[kind]

    assert_unauthorized(auth, authorization)
