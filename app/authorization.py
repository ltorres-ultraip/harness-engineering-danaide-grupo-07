"""Dependencia común de autorización para las operaciones de tickets de MDA-1."""

from collections.abc import Callable
from typing import Annotated, Literal

from fastapi import Header, HTTPException

from app.auth import ROLES, Authenticator, Identity
from app.schemas import ErrorResponse


def require_permission(
    authenticator: Authenticator, operation: Literal["create", "read"],
) -> Callable[[str | None], Identity]:
    """Autentica y aplica la matriz de roles antes de permitir acceso a tickets."""
    allowed_roles = {
        "create": ("soporte y producto", "ingeniería"),
        "read": ROLES,
    }[operation]

    def permission(
        authorization: Annotated[str | None, Header()] = None,
    ) -> Identity:
        identity = authenticator.authenticate(authorization)
        if identity.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=ErrorResponse(
                    code="permission_denied",
                    message="No tiene permiso para realizar esta operación.",
                ).model_dump(),
            )
        return identity

    return permission
