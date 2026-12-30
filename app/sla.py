"""Cálculo puro de vencimientos de SLA por prioridad para MDA-4."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


_ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")
_DURACIONES = {
    "crítica": (timedelta(minutes=15), timedelta(hours=2)),
    "alta": (timedelta(hours=1), timedelta(hours=4)),
    "media": (timedelta(hours=4), timedelta(hours=24)),
    "baja": (timedelta(hours=8), timedelta(hours=72)),
}


def calcular_vencimientos(
    *, prioridad: str, fecha_creacion: datetime
) -> tuple[datetime, datetime]:
    """Devolver primera respuesta y resolución desde la creación registrada.

    La creación ya tiene la precisión persistida por MDA-1. Sumar en UTC
    conserva horas corridas incluso ante cambios de offset de Buenos Aires.
    """
    if fecha_creacion.tzinfo is None or fecha_creacion.utcoffset() is None:
        raise ValueError("La fecha de creación debe incluir zona horaria.")

    creacion_utc = fecha_creacion.astimezone(timezone.utc)
    respuesta, resolucion = _DURACIONES[prioridad]
    return (
        (creacion_utc + respuesta).astimezone(_ARGENTINA),
        (creacion_utc + resolucion).astimezone(_ARGENTINA),
    )
