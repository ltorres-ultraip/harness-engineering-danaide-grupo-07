"""Evaluación pura de vencimientos y situaciones de SLA por prioridad para MDA-4."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


_ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")
_DURACIONES = {
    "crítica": (timedelta(minutes=15), timedelta(hours=2)),
    "alta": (timedelta(hours=1), timedelta(hours=4)),
    "media": (timedelta(hours=4), timedelta(hours=24)),
    "baja": (timedelta(hours=8), timedelta(hours=72)),
}


@dataclass(frozen=True)
class HitosSLA:
    """Eventos ya válidos; resolución representa exclusivamente el cierre."""

    primera_respuesta: datetime | None
    resolucion: datetime | None

    def __post_init__(self):
        for hito in (self.primera_respuesta, self.resolucion):
            if hito is not None and (hito.tzinfo is None or hito.utcoffset() is None):
                raise ValueError("Los hitos de SLA deben incluir zona horaria.")

    @property
    def primera_respuesta_efectiva(self) -> datetime | None:
        """Elegir el primer instante disponible, conservando su precisión."""
        return min(
            (hito for hito in (self.primera_respuesta, self.resolucion) if hito is not None),
            key=lambda hito: hito.astimezone(timezone.utc),
            default=None,
        )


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


@dataclass(frozen=True)
class ResultadoPlazoSLA:
    """Vencimiento y situación derivados de un único plazo."""

    vencimiento: datetime
    situacion: str


@dataclass(frozen=True)
class ResultadoSLA:
    """Resultados independientes e inmutables de ambos SLA."""

    primera_respuesta: ResultadoPlazoSLA
    resolucion: ResultadoPlazoSLA


def _minuto_utc(momento: datetime) -> datetime:
    """Truncar al minuto argentino y devolver su instante UTC para comparar."""
    if momento.tzinfo is None or momento.utcoffset() is None:
        raise ValueError("Los momentos de SLA deben incluir zona horaria.")
    return (
        momento.astimezone(_ARGENTINA)
        .replace(second=0, microsecond=0)
        .astimezone(timezone.utc)
    )


def _evaluar_plazo(
    vencimiento: datetime, hito: datetime | None, referencia_utc: datetime
) -> ResultadoPlazoSLA:
    vencimiento_utc = vencimiento.astimezone(timezone.utc)
    if hito is None:
        situacion = (
            "pendiente_en_plazo" if referencia_utc <= vencimiento_utc
            else "vencido_sin_completar"
        )
    else:
        situacion = (
            "completado_a_tiempo" if _minuto_utc(hito) <= vencimiento_utc
            else "completado_fuera_de_plazo"
        )
    return ResultadoPlazoSLA(vencimiento=vencimiento, situacion=situacion)


def evaluar_sla(
    *, prioridad: str, fecha_creacion: datetime, hitos: HitosSLA, referencia: datetime
) -> ResultadoSLA:
    """Evaluar ambos SLA con eventos ya válidos y una referencia explícita.

    El minuto límite completo está incluido. Con hito se compara su instante,
    sin filtrarlo por la consulta; sin hito se usa la referencia recibida.
    """
    referencia_utc = _minuto_utc(referencia)
    respuesta, resolucion = calcular_vencimientos(
        prioridad=prioridad, fecha_creacion=fecha_creacion
    )
    return ResultadoSLA(
        primera_respuesta=_evaluar_plazo(
            respuesta, hitos.primera_respuesta_efectiva, referencia_utc
        ),
        resolucion=_evaluar_plazo(resolucion, hitos.resolucion, referencia_utc),
    )
