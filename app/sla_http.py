"""Referencia temporal de recepción HTTP para la evaluación de SLA."""

from collections.abc import Callable
from datetime import datetime, timezone

from starlette.types import ASGIApp, Receive, Scope, Send


def reloj_sla() -> datetime:
    """Reloj UTC independiente del utilizado para autenticar credenciales."""
    return datetime.now(timezone.utc)


class ReferenciaSLAMiddleware:
    """Capturar una vez al entrar, antes de procesar cada petición HTTP."""

    def __init__(self, app: ASGIApp, *, clock: Callable[[], datetime] = reloj_sla):
        self.app = app
        self.clock = clock

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http":
            referencia = self.clock()
            scope.setdefault("state", {})["sla_referencia"] = referencia
        await self.app(scope, receive, send)
