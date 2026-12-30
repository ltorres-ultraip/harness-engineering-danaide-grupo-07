"""T03: evaluador puro; hitos sintéticos ya válidos, sin flujos de MDA-2/3.

Contrato del plan: evaluar_sla recibe prioridad, creación, HitosSLA y referencia
explícita. Devuelve ramas primera_respuesta/resolucion con vencimiento y situacion.
Los oráculos son fechas y códigos explícitos; no se usa el cálculo productivo
para construirlos. Las garantías HTTP de referencia única no se acreditan aquí.
"""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from app.sla import HitosSLA, evaluar_sla


ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")
CREACION = "2026-12-29T10:00:00-03:00"
VENCIMIENTOS_P1 = ("2026-12-29T10:15:00-03:00", "2026-12-29T12:00:00-03:00")


def instante(valor):
    return None if valor is None else datetime.fromisoformat(valor)


def evaluar_p1(referencia, respuesta=None, cierre=None):
    """Horas de los ejemplos P1 del spec, todas del 29/12/2026 en Buenos Aires."""
    def hora(valor):
        return None if valor is None else instante(f"2026-12-29T{valor}-03:00")

    return evaluar_sla(
        prioridad="crítica",
        fecha_creacion=instante(CREACION),
        hitos=HitosSLA(primera_respuesta=hora(respuesta), resolucion=hora(cierre)),
        referencia=hora(referencia),
    )


def comprobar_resultado(resultado, respuesta, resolucion, vencimientos=VENCIMIENTOS_P1):
    assert (resultado.primera_respuesta.situacion, resultado.resolucion.situacion) == (
        respuesta, resolucion,
    )
    for plazo, esperado in zip(
        (resultado.primera_respuesta, resultado.resolucion), vencimientos, strict=True
    ):
        assert plazo.vencimiento is not None
        # Comparar instantes en UTC evita la igualdad ambigua durante fold=1.
        assert plazo.vencimiento.astimezone(timezone.utc) == instante(esperado).astimezone(timezone.utc)
        assert plazo.vencimiento.isoformat() == esperado


@pytest.mark.parametrize(
    "referencia,respuesta,cierre,situacion_respuesta,situacion_resolucion",
    [
        ("10:14:59", None, None, "pendiente_en_plazo", "pendiente_en_plazo"),
        ("10:15:00", None, None, "pendiente_en_plazo", "pendiente_en_plazo"),
        ("10:15:59", None, None, "pendiente_en_plazo", "pendiente_en_plazo"),
        ("10:16:00", None, None, "vencido_sin_completar", "pendiente_en_plazo"),
        ("12:01:00", "10:15:59", None, "completado_a_tiempo", "vencido_sin_completar"),
        ("10:17:00", "10:16:00", None, "completado_fuera_de_plazo", "pendiente_en_plazo"),
        ("12:01:00", "10:20:00", "11:00:00", "completado_fuera_de_plazo", "completado_a_tiempo"),
        ("12:01:00", None, "10:10:00", "completado_a_tiempo", "completado_a_tiempo"),
        ("12:01:00", "10:20:00", "10:10:00", "completado_a_tiempo", "completado_a_tiempo"),
        ("12:01:00", "10:05:00", "12:00:59", "completado_a_tiempo", "completado_a_tiempo"),
        ("12:02:00", "10:05:00", "12:01:00", "completado_a_tiempo", "completado_fuera_de_plazo"),
        ("12:01:00", None, None, "vencido_sin_completar", "vencido_sin_completar"),
        ("10:05:00", None, None, "pendiente_en_plazo", "pendiente_en_plazo"),
        ("10:16:00", None, None, "vencido_sin_completar", "pendiente_en_plazo"),
    ],
    ids=[
        "consulta-anterior", "consulta-limite", "consulta-ultimo-segundo",
        "consulta-minuto-siguiente", "respuesta-a-tiempo-resolucion-pendiente-vencida",
        "respuesta-tardia", "respuesta-tardia-cierre-a-tiempo", "solo-cierre",
        "cierre-anterior-a-respuesta", "cierre-ultimo-segundo", "cierre-tardio",
        "ambos-vencidos-sin-proceso-mda6", "creacion-original-sin-hitos",
        "propuesta-no-confirmada-sin-eventos-validos",
    ],
)
def test_r3_r4_r5_r6_r10_ejemplos_temporales_del_spec(
    referencia, respuesta, cierre, situacion_respuesta, situacion_resolucion
):
    resultado = evaluar_p1(referencia, respuesta, cierre)

    comprobar_resultado(resultado, situacion_respuesta, situacion_resolucion)


@pytest.mark.parametrize(
    "plazo,referencia,situacion",
    [
        ("primera_respuesta", "10:14:59", "pendiente_en_plazo"),
        ("primera_respuesta", "10:15:00", "pendiente_en_plazo"),
        ("primera_respuesta", "10:15:59", "pendiente_en_plazo"),
        ("primera_respuesta", "10:15:59.999999", "pendiente_en_plazo"),
        ("primera_respuesta", "10:16:00", "vencido_sin_completar"),
        ("primera_respuesta", "23:59:59", "vencido_sin_completar"),
        ("resolucion", "11:59:59", "pendiente_en_plazo"),
        ("resolucion", "12:00:00", "pendiente_en_plazo"),
        ("resolucion", "12:00:59", "pendiente_en_plazo"),
        ("resolucion", "12:00:59.999999", "pendiente_en_plazo"),
        ("resolucion", "12:01:00", "vencido_sin_completar"),
        ("resolucion", "23:59:59", "vencido_sin_completar"),
    ],
)
def test_r3_r4_minuto_limite_completo_sin_hito_en_cada_sla(plazo, referencia, situacion):
    resultado = evaluar_p1(referencia)

    assert getattr(resultado, plazo).situacion == situacion


@pytest.mark.parametrize("referencia", ["13:30:00", "23:59:59.999999"])
@pytest.mark.parametrize(
    "plazo,hito,situacion",
    [
        ("primera_respuesta", "10:14:59", "completado_a_tiempo"),
        ("primera_respuesta", "10:15:00", "completado_a_tiempo"),
        ("primera_respuesta", "10:15:59", "completado_a_tiempo"),
        ("primera_respuesta", "10:15:59.999999", "completado_a_tiempo"),
        ("primera_respuesta", "10:16:00", "completado_fuera_de_plazo"),
        ("primera_respuesta", "11:00:00", "completado_fuera_de_plazo"),
        ("resolucion", "11:59:59", "completado_a_tiempo"),
        ("resolucion", "12:00:00", "completado_a_tiempo"),
        ("resolucion", "12:00:59", "completado_a_tiempo"),
        ("resolucion", "12:00:59.999999", "completado_a_tiempo"),
        ("resolucion", "12:01:00", "completado_fuera_de_plazo"),
        ("resolucion", "13:00:00", "completado_fuera_de_plazo"),
    ],
)
def test_r5_r6_hito_en_frontera_de_cada_sla_conserva_situacion_al_consultar_despues(
    plazo, hito, situacion, referencia
):
    if plazo == "primera_respuesta":
        resultado = evaluar_p1(referencia, respuesta=hito)
        comprobar_resultado(resultado, situacion, "vencido_sin_completar")
    else:
        resultado = evaluar_p1(referencia, respuesta="10:05:00", cierre=hito)
        comprobar_resultado(resultado, "completado_a_tiempo", situacion)


@pytest.mark.parametrize(
    "prioridad,referencia,respuesta,cierre,vencimientos,situaciones",
    [
        ("crítica", "2026-12-29T10:16:00-03:00", None, None,
         VENCIMIENTOS_P1, ("vencido_sin_completar", "pendiente_en_plazo")),
        ("alta", "2026-12-29T14:00:59-03:00", "2026-12-29T11:00:59-03:00", None,
         ("2026-12-29T11:00:00-03:00", "2026-12-29T14:00:00-03:00"),
         ("completado_a_tiempo", "pendiente_en_plazo")),
        ("media", "2026-12-30T10:01:00-03:00", "2026-12-29T14:01:00-03:00", None,
         ("2026-12-29T14:00:00-03:00", "2026-12-30T10:00:00-03:00"),
         ("completado_fuera_de_plazo", "vencido_sin_completar")),
        ("baja", "2027-01-01T11:00:00-03:00", None, "2027-01-01T10:00:59-03:00",
         ("2026-12-29T18:00:00-03:00", "2027-01-01T10:00:00-03:00"),
         ("completado_fuera_de_plazo", "completado_a_tiempo")),
    ],
)
def test_r3_r4_r5_r6_situaciones_segun_prioridad(
    prioridad, referencia, respuesta, cierre, vencimientos, situaciones
):
    resultado = evaluar_sla(
        prioridad=prioridad, fecha_creacion=instante(CREACION),
        hitos=HitosSLA(primera_respuesta=instante(respuesta), resolucion=instante(cierre)),
        referencia=instante(referencia),
    )

    comprobar_resultado(resultado, *situaciones, vencimientos=vencimientos)


@pytest.mark.parametrize("referencia", ["10:01:00", "23:59:59"])
@pytest.mark.parametrize(
    "respuesta,cierre,situaciones",
    [
        ("10:16:00", "12:01:00", ("completado_fuera_de_plazo", "completado_fuera_de_plazo")),
        (None, "10:10:00", ("completado_a_tiempo", "completado_a_tiempo")),
    ],
)
def test_r5_r6_r10_no_filtra_hitos_recibidos_segun_referencia(
    referencia, respuesta, cierre, situaciones
):
    # El dominio recibe eventos ya válidos; no decide si deben registrarse.
    resultado = evaluar_p1(referencia, respuesta, cierre)

    comprobar_resultado(resultado, *situaciones)


@pytest.mark.parametrize(
    "creacion,respuesta,cierre,referencia",
    [
        (CREACION, "2026-12-29T10:15:59.999999-03:00",
         "2026-12-29T12:00:59.999999-03:00", "2026-12-29T12:01:00-03:00"),
        ("2026-12-29T13:00:00+00:00", "2026-12-29T13:15:59.999999+00:00",
         "2026-12-29T15:00:59.999999+00:00", "2026-12-29T15:01:00+00:00"),
        ("2026-12-29T22:00:00+09:00", "2026-12-29T22:15:59.999999+09:00",
         "2026-12-30T00:00:59.999999+09:00", "2026-12-30T00:01:00+09:00"),
    ],
    ids=["argentina", "utc", "offset-positivo-y-otro-dia"],
)
def test_r5_r10_offsets_equivalentes_normalizan_hitos_al_minuto_argentino(
    creacion, respuesta, cierre, referencia
):
    resultado = evaluar_sla(
        prioridad="crítica", fecha_creacion=instante(creacion),
        hitos=HitosSLA(primera_respuesta=instante(respuesta), resolucion=instante(cierre)),
        referencia=instante(referencia),
    )

    comprobar_resultado(resultado, "completado_a_tiempo", "completado_a_tiempo")


@pytest.mark.parametrize(
    "creacion,respuesta,cierre,referencia,vencimientos,situaciones",
    [
        ("2008-03-15T23:00:00-02:00", None, None, "2008-03-15T23:16:00-03:00",
         ("2008-03-15T23:15:00-02:00", "2008-03-16T00:00:00-03:00"),
         ("vencido_sin_completar", "pendiente_en_plazo")),
        ("2008-03-15T23:00:00-02:00", "2008-03-15T23:10:59-03:00", None,
         "2008-03-15T23:16:00-03:00",
         ("2008-03-15T23:15:00-02:00", "2008-03-16T00:00:00-03:00"),
         ("completado_fuera_de_plazo", "pendiente_en_plazo")),
        ("2008-03-15T22:10:00-02:00", None, "2008-03-15T23:50:59-02:00",
         "2008-03-16T00:01:00-03:00",
         ("2008-03-15T22:25:00-02:00", "2008-03-15T23:10:00-03:00"),
         ("completado_fuera_de_plazo", "completado_a_tiempo")),
    ],
    ids=["consulta-despues-del-atraso", "respuesta-tardia-con-hora-menor",
         "cierre-a-tiempo-con-hora-mayor"],
)
def test_r3_r4_r5_r6_r10_compara_instantes_utc_durante_hora_argentina_repetida(
    creacion, respuesta, cierre, referencia, vencimientos, situaciones
):
    def local(valor):
        return None if valor is None else instante(valor).astimezone(ARGENTINA)

    resultado = evaluar_sla(
        prioridad="crítica", fecha_creacion=local(creacion),
        hitos=HitosSLA(primera_respuesta=local(respuesta), resolucion=local(cierre)),
        referencia=local(referencia),
    )

    comprobar_resultado(resultado, *situaciones, vencimientos=vencimientos)


@pytest.mark.parametrize("campo", ["fecha_creacion", "referencia"])
@pytest.mark.parametrize("con_hitos", [False, True], ids=["sin-hitos", "con-hitos"])
def test_rechaza_entradas_temporales_sin_zona_incluso_con_hitos(campo, con_hitos):
    valores = {
        "prioridad": "crítica", "fecha_creacion": instante(CREACION),
        "referencia": instante("2026-12-29T12:01:00-03:00"),
        "hitos": HitosSLA(
            primera_respuesta=None,
            resolucion=instante("2026-12-29T10:10:00-03:00") if con_hitos else None,
        ),
    }
    valores[campo] = valores[campo].replace(tzinfo=None)

    with pytest.raises(ValueError):
        evaluar_sla(**valores)


@pytest.mark.parametrize(
    "rama,campo",
    [(None, "primera_respuesta"), (None, "resolucion"),
     ("primera_respuesta", "vencimiento"), ("primera_respuesta", "situacion"),
     ("resolucion", "vencimiento"), ("resolucion", "situacion")],
)
def test_resultado_y_ambas_ramas_son_inmutables(rama, campo):
    resultado = evaluar_p1("10:05:00")
    objetivo = resultado if rama is None else getattr(resultado, rama)

    # Asignar incluso el mismo valor debe estar prohibido; no forzar un error de tipo.
    with pytest.raises(AttributeError):
        setattr(objetivo, campo, getattr(objetivo, campo))


def test_r3_r4_referencias_explicitas_preservan_entradas_y_resultados_anteriores():
    creacion = instante("2099-12-29T10:00:00-03:00")
    referencia = instante("2099-12-29T10:15:59.999999-03:00")
    hitos = HitosSLA(primera_respuesta=None, resolucion=None)
    entradas = (creacion.isoformat(), referencia.isoformat(), hitos)
    argumentos = {"prioridad": "crítica", "fecha_creacion": creacion, "hitos": hitos}

    anterior = evaluar_sla(**argumentos, referencia=referencia)
    posterior = evaluar_sla(**argumentos, referencia=instante("2099-12-29T12:01:00-03:00"))
    repetido = evaluar_sla(**argumentos, referencia=referencia)

    vencimientos = ("2099-12-29T10:15:00-03:00", "2099-12-29T12:00:00-03:00")
    comprobar_resultado(anterior, "pendiente_en_plazo", "pendiente_en_plazo", vencimientos)
    comprobar_resultado(posterior, "vencido_sin_completar", "vencido_sin_completar", vencimientos)
    comprobar_resultado(repetido, "pendiente_en_plazo", "pendiente_en_plazo", vencimientos)
    assert (creacion.isoformat(), referencia.isoformat(), hitos) == entradas
    assert hitos.primera_respuesta is None
    assert hitos.resolucion is None
