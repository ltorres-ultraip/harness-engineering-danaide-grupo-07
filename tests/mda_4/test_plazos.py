"""T01: vencimientos exactos; sin situaciones ni flujos de atención.

Contrato interno de T01: calcular_vencimientos(prioridad=..., fecha_creacion=...)
devuelve (primera_respuesta, resolucion), dos datetime con zona Buenos Aires.
Los resultados esperados son fechas explícitas del spec y del plan D1/D2.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy.orm import Session

from app.models import Base, Ticket
from app.schemas import TicketCreate
from app.sla import calcular_vencimientos


ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")
PRIORIDADES = ("crítica", "alta", "media", "baja")
PLAZOS_DESDE_LAS_DIEZ = [
    ("crítica", "2026-12-29T10:15:00-03:00", "2026-12-29T12:00:00-03:00"),
    ("alta", "2026-12-29T11:00:00-03:00", "2026-12-29T14:00:00-03:00"),
    ("media", "2026-12-29T14:00:00-03:00", "2026-12-30T10:00:00-03:00"),
    ("baja", "2026-12-29T18:00:00-03:00", "2027-01-01T10:00:00-03:00"),
]


def comprobar_vencimientos(actual, respuesta, resolucion):
    """Comparar instantes y representación; datetime.__eq__ solo compara instantes."""
    esperados = (respuesta, resolucion)
    assert actual == tuple(datetime.fromisoformat(valor) for valor in esperados)
    assert tuple(valor.isoformat() for valor in actual) == esperados


@pytest.mark.parametrize("nivel", (1, 2, 3))
@pytest.mark.parametrize("prioridad,respuesta,resolucion", PLAZOS_DESDE_LAS_DIEZ)
def test_r1_plazos_desde_minuto_persistido_independientes_del_nivel(
    db_session, nivel, prioridad, respuesta, resolucion
):
    Base.metadata.create_all(db_session.get_bind())
    ticket = Ticket.from_create(
        TicketCreate(
            cliente="cliente-demo-mda4",
            categoria="Red sintética",
            prioridad=prioridad,
            titulo="Ticket sintético de plazos",
            descripcion="Datos exclusivamente sintéticos de T01.",
        ),
        clock=lambda: datetime.fromisoformat("2026-12-29T10:00:59.999999-03:00"),
    )
    ticket.nivel_soporte = nivel
    db_session.add(ticket)
    db_session.commit()
    identificador = ticket.id

    # Leer realmente de SQLite en otra sesión; el cálculo solo recibe creación/prioridad.
    with Session(db_session.get_bind()) as reader:
        persistido = reader.get(Ticket, identificador)
        assert persistido.nivel_soporte == nivel
        assert persistido.fecha_creacion.isoformat() == "2026-12-29T10:00:00-03:00"
        actual = calcular_vencimientos(
            prioridad=persistido.prioridad, fecha_creacion=persistido.fecha_creacion
        )

    comprobar_vencimientos(actual, respuesta, resolucion)


@pytest.mark.parametrize(
    "prioridad,creacion,respuesta,resolucion",
    [
        ("crítica", "2026-12-29T23:50:00-03:00",
         "2026-12-30T00:05:00-03:00", "2026-12-30T01:50:00-03:00"),
        ("alta", "2026-04-30T23:30:00-03:00",
         "2026-05-01T00:30:00-03:00", "2026-05-01T03:30:00-03:00"),
        ("media", "2026-12-31T22:00:00-03:00",
         "2027-01-01T02:00:00-03:00", "2027-01-01T22:00:00-03:00"),
        ("baja", "2026-12-04T18:00:00-03:00",
         "2026-12-05T02:00:00-03:00", "2026-12-07T18:00:00-03:00"),
        ("baja", "2026-12-25T18:00:00-03:00",
         "2026-12-26T02:00:00-03:00", "2026-12-28T18:00:00-03:00"),
        ("baja", "2027-01-31T20:00:00-03:00",
         "2027-02-01T04:00:00-03:00", "2027-02-03T20:00:00-03:00"),
        ("baja", "2026-12-31T20:00:00-03:00",
         "2027-01-01T04:00:00-03:00", "2027-01-03T20:00:00-03:00"),
        ("media", "2026-12-29T21:00:00-03:00",
         "2026-12-30T01:00:00-03:00", "2026-12-30T21:00:00-03:00"),
    ],
    ids=["noche", "alta-fin-de-mes", "media-fin-de-anio", "viernes-a-lunes",
         "feriado-sin-prorroga", "baja-fin-de-mes", "baja-fin-de-anio", "media-noche"],
)
def test_r1_horas_corridas_en_noches_feriados_y_cambios_de_calendario(
    prioridad, creacion, respuesta, resolucion
):
    actual = calcular_vencimientos(
        prioridad=prioridad,
        fecha_creacion=datetime.fromisoformat(creacion).astimezone(ARGENTINA),
    )

    comprobar_vencimientos(actual, respuesta, resolucion)


@pytest.mark.parametrize(
    "creacion",
    ["2026-12-29T10:00:00-03:00", "2026-12-29T13:00:00+00:00",
     "2026-12-29T22:00:00+09:00"],
    ids=["argentina", "utc", "offset-positivo"],
)
@pytest.mark.parametrize("prioridad,respuesta,resolucion", PLAZOS_DESDE_LAS_DIEZ)
def test_r1_offsets_equivalentes_producen_vencimientos_en_buenos_aires(
    creacion, prioridad, respuesta, resolucion
):
    actual = calcular_vencimientos(
        prioridad=prioridad, fecha_creacion=datetime.fromisoformat(creacion)
    )

    comprobar_vencimientos(actual, respuesta, resolucion)


@pytest.mark.parametrize(
    "creacion,respuesta,resolucion",
    [
        ("2007-12-29T23:00:00-03:00", "2007-12-30T08:00:00-02:00",
         "2008-01-02T00:00:00-02:00"),
        ("2008-03-15T22:00:00-02:00", "2008-03-16T05:00:00-03:00",
         "2008-03-18T21:00:00-03:00"),
    ],
    ids=["adelanto-del-reloj", "atraso-del-reloj"],
)
def test_r1_suma_tiempo_transcurrido_ante_cambio_historico_de_offset(
    creacion, respuesta, resolucion
):
    actual = calcular_vencimientos(
        prioridad="baja",
        fecha_creacion=datetime.fromisoformat(creacion).astimezone(ARGENTINA),
    )

    comprobar_vencimientos(actual, respuesta, resolucion)


@pytest.mark.parametrize("prioridad", PRIORIDADES)
def test_rechaza_fecha_de_creacion_sin_zona(prioridad):
    # Contrato técnico D2; no es una validación HTTP nueva ni un R independiente.
    with pytest.raises(ValueError):
        calcular_vencimientos(
            prioridad=prioridad, fecha_creacion=datetime(2026, 12, 29, 10)
        )
