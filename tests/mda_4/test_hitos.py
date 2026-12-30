"""T02: seleccionar hitos válidos sintéticos, sin evaluar situaciones de SLA.

Contrato interno: HitosSLA(primera_respuesta=..., resolucion=...) conserva
los eventos recibidos; primera_respuesta_efectiva devuelve el menor instante
disponible, sin truncarlo al minuto. Resolución conserva solo el cierre válido.
No acredita registro, permisos ni validez de eventos de MDA-2/3.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from app.sla import HitosSLA


def instante(valor):
    return None if valor is None else datetime.fromisoformat(valor)


@pytest.mark.parametrize(
    "respuesta,cierre,efectiva",
    [
        (None, None, None),
        ("2026-12-29T10:05:00-03:00", None, "2026-12-29T10:05:00-03:00"),
        (None, "2026-12-29T10:10:00-03:00", "2026-12-29T10:10:00-03:00"),
        ("2026-12-29T10:05:00-03:00", "2026-12-29T11:00:00-03:00",
         "2026-12-29T10:05:00-03:00"),
        ("2026-12-29T10:20:00-03:00", "2026-12-29T10:10:00-03:00",
         "2026-12-29T10:10:00-03:00"),
        ("2026-12-29T10:10:00-03:00", "2026-12-29T10:10:00-03:00",
         "2026-12-29T10:10:00-03:00"),
        ("2026-12-29T10:10:01-03:00", "2026-12-29T10:10:59-03:00",
         "2026-12-29T10:10:01-03:00"),
        ("2026-12-29T10:10:59-03:00", "2026-12-29T10:10:01-03:00",
         "2026-12-29T10:10:01-03:00"),
        ("2026-12-29T10:10:00.000001-03:00", "2026-12-29T10:10:00.000002-03:00",
         "2026-12-29T10:10:00.000001-03:00"),
        ("2026-12-29T10:10:00.000002-03:00", "2026-12-29T10:10:00.000001-03:00",
         "2026-12-29T10:10:00.000001-03:00"),
        ("2026-12-29T13:05:00+00:00", "2026-12-29T10:10:00-03:00",
         "2026-12-29T13:05:00+00:00"),
        ("2026-12-29T10:10:00-03:00", "2026-12-29T13:05:00+00:00",
         "2026-12-29T13:05:00+00:00"),
        ("2026-12-29T13:10:00+00:00", "2026-12-29T10:10:00-03:00",
         "2026-12-29T13:10:00+00:00"),
    ],
    ids=[
        "sin-eventos-validos-incluye-propuesta-sin-confirmar",
        "solo-respuesta-no-completa-resolucion", "solo-cierre-completa-ambos",
        "respuesta-anterior", "cierre-anterior", "iguales",
        "respuesta-segundos-anterior", "cierre-segundos-anterior",
        "respuesta-microsegundos-anterior", "cierre-microsegundos-anterior",
        "respuesta-utc-anterior", "cierre-utc-anterior", "instantes-equivalentes",
    ],
)
def test_r2_r10_selecciona_respuesta_mas_temprana_y_resolucion_solo_cierre(
    respuesta, cierre, efectiva
):
    # Sin eventos válidos, una propuesta no confirmada no aporta ningún hito.
    respuesta_registrada = instante(respuesta)
    cierre_registrado = instante(cierre)
    hitos = HitosSLA(
        primera_respuesta=respuesta_registrada, resolucion=cierre_registrado
    )

    assert hitos.primera_respuesta_efectiva == instante(efectiva)
    assert hitos.resolucion is cierre_registrado
    assert hitos.primera_respuesta is respuesta_registrada


@pytest.mark.parametrize("respuesta_primero", [True, False], ids=["respuesta", "cierre"])
def test_r2_compara_instantes_utc_durante_hora_argentina_repetida(respuesta_primero):
    argentina = ZoneInfo("America/Argentina/Buenos_Aires")
    temprano = instante("2008-03-15T23:45:30-02:00").astimezone(argentina)
    tardio = instante("2008-03-15T23:15:10-03:00").astimezone(argentina)
    # La hora de pared menor corresponde al instante posterior tras el atraso.
    assert temprano.fold == 0
    assert tardio.fold == 1
    respuesta, cierre = (temprano, tardio) if respuesta_primero else (tardio, temprano)
    hitos = HitosSLA(primera_respuesta=respuesta, resolucion=cierre)

    efectiva = hitos.primera_respuesta_efectiva
    assert efectiva is not None
    assert efectiva.isoformat() == "2008-03-15T23:45:30-02:00"
    assert hitos.resolucion is cierre


def test_r2_no_descarta_hitos_por_el_reloj_actual():
    # No hay fecha de consulta en esta selección. No descartar eventos futuros
    # por compararlos con now(); T03 recibirá su referencia explícita.
    respuesta = instante("2099-12-29T10:05:59.999999-03:00")
    cierre = instante("2099-12-29T10:10:00-03:00")
    hitos = HitosSLA(primera_respuesta=respuesta, resolucion=cierre)

    assert hitos.primera_respuesta_efectiva == respuesta
    assert hitos.resolucion is cierre


@pytest.mark.parametrize("campo", ["primera_respuesta", "resolucion"])
def test_rechaza_hitos_sin_zona_horaria(campo):
    # Contrato técnico D2: no interpretar fechas usando la zona del host.
    valores = {"primera_respuesta": None, "resolucion": None}
    valores[campo] = datetime(2026, 12, 29, 10, 10)

    with pytest.raises(ValueError):
        hitos = HitosSLA(**valores)
        _ = hitos.primera_respuesta_efectiva
