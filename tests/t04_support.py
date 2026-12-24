"""Ayudas sintéticas y contrato de pruebas de T04, sin implementar autenticación.

Contrato propuesto para GREEN: Authenticator.from_env(clock=...) carga una
instantánea de AUTH_IDENTITIES_JSON y AUTH_TOKEN_TTL_HOURS. authenticate recibe
la cabecera Authorization y devuelve identity, role, issued_at y expires_at,
o lanza HTTPException(401) con detalle compatible con ErrorResponse.
AuthConfigurationError identifica una configuración que no se puede cargar.
Las importaciones locales permiten recolectar las pruebas antes de crear auth.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import secrets
from zoneinfo import ZoneInfo

from fastapi import HTTPException
import pytest

from app.schemas import ErrorResponse


ISSUED_AT = datetime(
    2026, 12, 4, 9, 0, 37, 123456,
    tzinfo=ZoneInfo("America/Argentina/Buenos_Aires"),
)
EXPIRES_AT = ISSUED_AT + timedelta(hours=24)
ROLES = ("soporte y producto", "operaciones", "ingeniería")


@dataclass
class ControlledClock:
    now: datetime

    def __call__(self):
        return self.now


def identity_record(identity="soporte-demo-01", role=ROLES[0], *,
                    issued_at=ISSUED_AT, expires_at=EXPIRES_AT):
    return {
        "identity": identity,
        "role": role,
        "token": secrets.token_urlsafe(32),
        "issued_at": issued_at.isoformat(),
        "expires_at": expires_at.isoformat(),
    }


def configure(monkeypatch, records, *, ttl="24"):
    monkeypatch.setenv("AUTH_IDENTITIES_JSON", json.dumps(records))
    monkeypatch.setenv("AUTH_TOKEN_TTL_HOURS", ttl)


def load_auth(clock):
    from app.auth import Authenticator

    return Authenticator.from_env(clock=clock)


def bearer(record):
    return f"Bearer {record['token']}"


def assert_identity(actual, record):
    assert actual.identity == record["identity"]
    assert actual.role == record["role"]
    for name in ("issued_at", "expires_at"):
        stamp = getattr(actual, name)
        assert stamp.tzinfo is not None and stamp.utcoffset() is not None
        assert stamp == datetime.fromisoformat(record[name])


def assert_unauthorized(auth, authorization):
    with pytest.raises(HTTPException) as raised:
        auth.authenticate(authorization)

    error = raised.value
    assert error.status_code == 401
    detail = ErrorResponse.model_validate(error.detail)
    assert detail.code.strip()
    assert detail.message.strip()
    if authorization:
        # Un nombre de esquema sin token no es una credencial que deba ocultarse.
        token = (authorization.partition(" ")[2].strip()
                 if " " in authorization else authorization)
        if token:
            assert token not in str(error.detail)


def assert_configuration_rejected(clock):
    from app.auth import AuthConfigurationError

    with pytest.raises(AuthConfigurationError) as raised:
        load_auth(clock)

    assert str(raised.value).strip()
    return raised.value
