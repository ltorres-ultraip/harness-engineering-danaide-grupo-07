"""Modelo de persistencia de tickets de MDA-1."""

from collections.abc import Callable
from datetime import datetime, timezone
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from sqlalchemy import DateTime, String, Uuid
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

from app.schemas import TicketCreate


ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")


class TicketDateTime(TypeDecorator):
    """Persiste UTC y restituye la zona argentina, también sobre SQLite."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("La fecha de creación debe incluir zona horaria.")
        utc = value.astimezone(timezone.utc)
        return utc.replace(tzinfo=None) if dialect.name == "sqlite" else utc

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(ARGENTINA)


class Base(DeclarativeBase):
    pass


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    cliente: Mapped[str] = mapped_column(String(255))
    categoria: Mapped[str] = mapped_column(String(255))
    prioridad: Mapped[str] = mapped_column(String(7))
    titulo: Mapped[str] = mapped_column(String(200))
    descripcion: Mapped[str] = mapped_column(String(32_767))
    fecha_creacion: Mapped[datetime] = mapped_column(TicketDateTime())
    estado: Mapped[str] = mapped_column(String(7), default="abierto")
    nivel_soporte: Mapped[int] = mapped_column(default=1)
    asignacion: Mapped[str | None] = mapped_column(String)

    @classmethod
    def from_create(
        cls,
        payload: TicketCreate,
        *,
        clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    ) -> "Ticket":
        now = clock()
        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError("El reloj debe devolver una fecha con zona horaria.")
        created_at = now.astimezone(ARGENTINA).replace(second=0, microsecond=0)
        return cls(**payload.model_dump(), fecha_creacion=created_at)
