"""Resolución de identidades sintéticas mediante configuración externa."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from typing import Literal

from fastapi import HTTPException

from app.schemas import ErrorResponse


Role = Literal["soporte y producto", "operaciones", "ingeniería"]
ROLES = ("soporte y producto", "operaciones", "ingeniería")


class AuthConfigurationError(ValueError):
    """La configuración de autenticación no puede cargarse de forma segura."""


@dataclass(frozen=True)
class Identity:
    """Identidad resuelta sin incluir la credencial en los datos devueltos."""

    identity: str
    role: Role
    issued_at: datetime
    expires_at: datetime


class Authenticator:
    """Una instantánea por instancia; recargar el entorno requiere reconstruirla."""

    def __init__(self, identities: dict[str, Identity], clock: Callable[[], datetime]):
        self._identities = dict(identities)
        self._clock = clock

    @classmethod
    def from_env(
        cls,
        *,
        clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    ) -> "Authenticator":
        try:
            # El TTL pertenece a la emisión externa. Los registros ya emitidos
            # conservan expires_at aunque cambie este valor entre reinicios.
            ttl_hours = int(os.environ["AUTH_TOKEN_TTL_HOURS"])
            if ttl_hours <= 0:
                raise ValueError
            records = json.loads(os.environ["AUTH_IDENTITIES_JSON"])
            if not isinstance(records, list):
                raise ValueError

            identities = {}
            for record in records:
                if not isinstance(record, dict):
                    raise ValueError
                for field in ("identity", "role", "token", "issued_at", "expires_at"):
                    value = record[field]
                    if not isinstance(value, str) or not value.strip():
                        raise ValueError
                if record["role"] not in ROLES:
                    raise ValueError
                token = record["token"]
                if token in identities or any(char.isspace() for char in token):
                    raise ValueError
                issued_at = datetime.fromisoformat(record["issued_at"])
                expires_at = datetime.fromisoformat(record["expires_at"])
                if (issued_at.utcoffset() is None or expires_at.utcoffset() is None
                        or expires_at <= issued_at):
                    raise ValueError
                identities[token] = Identity(
                    identity=record["identity"],
                    role=record["role"],
                    issued_at=issued_at,
                    expires_at=expires_at,
                )
        except (KeyError, TypeError, ValueError, OverflowError):
            # No propagar el JSON, los valores recibidos ni excepciones que
            # puedan revelar credenciales en mensajes o trazas.
            raise AuthConfigurationError(
                "Configuración de autenticación inválida o incompleta: "
                "revise AUTH_IDENTITIES_JSON y AUTH_TOKEN_TTL_HOURS."
            ) from None
        return cls(identities, clock)

    def authenticate(self, authorization: str | None) -> Identity:
        parts = authorization.split() if authorization else []
        identity = (
            self._identities.get(parts[1])
            if len(parts) == 2 and parts[0].lower() == "bearer"
            else None
        )
        if identity is None:
            raise HTTPException(
                status_code=401,
                detail=ErrorResponse(
                    code="authentication_error",
                    message="Se requiere una credencial Bearer válida.",
                ).model_dump(),
                headers={"WWW-Authenticate": "Bearer"},
            )
        now = self._clock()
        if now.utcoffset() is None:
            raise ValueError("El reloj debe devolver una fecha con zona horaria.")
        if now >= identity.expires_at:
            raise HTTPException(
                status_code=401,
                detail=ErrorResponse(
                    code="authentication_expired",
                    message="La credencial de autenticación está vencida.",
                ).model_dump(),
                headers={"WWW-Authenticate": "Bearer"},
            )
        return identity
