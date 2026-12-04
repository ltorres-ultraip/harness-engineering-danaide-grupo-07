"""Contratos de entrada, salida y error de MDA-1."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


Priority = Literal["crítica", "alta", "media", "baja"]


class TicketCreate(BaseModel):
    """Solo los cinco campos editables al crear; los demás se rechazan."""

    model_config = ConfigDict(extra="forbid")

    cliente: str = Field(strict=True, min_length=1, max_length=255)
    categoria: str = Field(strict=True, min_length=1, max_length=255)
    prioridad: Priority
    titulo: str = Field(strict=True, min_length=1, max_length=200)
    descripcion: str = Field(strict=True, min_length=1, max_length=32_767)

    @field_validator("cliente", "categoria", "titulo", "descripcion")
    @classmethod
    def reject_whitespace_only(cls, value: str) -> str:
        # Comprobar los blancos sin recortar el contenido ni alterar su longitud.
        if not value.strip():
            raise ValueError("El campo no puede contener solo espacios.")
        return value


class TicketDetail(BaseModel):
    """Representa datos ya generados; no asigna ID, fecha ni valores iniciales."""

    cliente: str
    categoria: str
    prioridad: Priority
    titulo: str
    descripcion: str
    id: UUID
    fecha_creacion: datetime
    estado: str
    nivel_soporte: int
    asignacion: str | None


class TicketList(BaseModel):
    """Contrato de salida; la consulta y el conteo se implementan por separado."""

    items: list[TicketDetail]
    total: int


class ErrorResponse(BaseModel):
    """Formato común sin campos para copiar el cuerpo o valores de entrada."""

    code: str
    message: str
    field: str | None = None
