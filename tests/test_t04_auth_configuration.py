"""T04: carga segura del contrato externo aprobado; sin credenciales por defecto."""

from datetime import timedelta
import json

import pytest

from t04_support import (
    ISSUED_AT, ControlledClock, assert_configuration_rejected, configure,
    identity_record,
)


@pytest.mark.parametrize(
    "missing", ["AUTH_IDENTITIES_JSON", "AUTH_TOKEN_TTL_HOURS", "both"],
)
def test_t04_r01_missing_configuration_cannot_enable_anonymous_access(monkeypatch, missing):
    configure(monkeypatch, [identity_record()])
    for name in ("AUTH_IDENTITIES_JSON", "AUTH_TOKEN_TTL_HOURS"):
        if missing in (name, "both"):
            monkeypatch.delenv(name)

    assert_configuration_rejected(ControlledClock(ISSUED_AT))


@pytest.mark.parametrize("ttl", ["", "0", "-1", "not-hours"])
def test_t04_r01_invalid_ttl_configuration_is_rejected(monkeypatch, ttl):
    configure(monkeypatch, [identity_record()], ttl=ttl)

    assert_configuration_rejected(ControlledClock(ISSUED_AT))


@pytest.mark.parametrize("raw", ["", "[", "null", "{}"])
def test_t04_r01_invalid_identity_configuration_is_rejected(monkeypatch, raw):
    configure(monkeypatch, [identity_record()])
    monkeypatch.setenv("AUTH_IDENTITIES_JSON", raw)

    assert_configuration_rejected(ControlledClock(ISSUED_AT))


@pytest.mark.parametrize("field", ["identity", "role", "token", "issued_at", "expires_at"])
def test_t04_r01_incomplete_record_is_rejected_even_with_another_valid_record(
    monkeypatch, field
):
    incomplete = identity_record()
    del incomplete[field]
    configure(monkeypatch, [identity_record("usuario-demo-02"), incomplete])

    assert_configuration_rejected(ControlledClock(ISSUED_AT))


@pytest.mark.parametrize(
    "field,value",
    [
        ("identity", ""),
        ("role", "administrador"),
        ("token", ""),
        ("issued_at", "not-a-date"),
        ("expires_at", "not-a-date"),
        ("issued_at", "2026-12-04T09:00:37.123456"),
        ("expires_at", "2026-12-05T09:00:37.123456"),
        ("expires_at", ISSUED_AT.isoformat()),
        ("expires_at", (ISSUED_AT - timedelta(seconds=1)).isoformat()),
    ],
    ids=["empty-identity", "unknown-role", "empty-token", "invalid-issued-at",
         "invalid-expires-at", "naive-issued-at", "naive-expires-at",
         "empty-lifetime", "negative-lifetime"],
)
def test_t04_r01_invalid_record_is_rejected(monkeypatch, field, value):
    record = identity_record()
    record[field] = value
    configure(monkeypatch, [record])

    error = assert_configuration_rejected(ControlledClock(ISSUED_AT))

    if record["token"]:
        assert record["token"] not in str(error)


def test_t04_configuration_error_does_not_expose_credential_from_malformed_json(monkeypatch):
    record = identity_record()
    configure(monkeypatch, [record])
    monkeypatch.setenv("AUTH_IDENTITIES_JSON", json.dumps([record])[:-1])

    error = assert_configuration_rejected(ControlledClock(ISSUED_AT))

    assert record["token"] not in str(error)
