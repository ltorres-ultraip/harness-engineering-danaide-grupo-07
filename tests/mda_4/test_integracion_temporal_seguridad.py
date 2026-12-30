"""T07: recepción HTTP única, autenticación real y confidencialidad de logs."""

from contextlib import contextmanager
from datetime import datetime, timedelta
from importlib import reload
from types import SimpleNamespace

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import event
from sqlalchemy.engine import Engine

from app.sla import HitosSLA
from t04_support import ROLES, configure, identity_record
from t06_support import assert_detail_fields, headers, payload
import t14_support
from t14_support import LEVELS, assert_private_logs, service_logs


# Conservar el registro de pytest y todas las aserciones, sin suprimir F811.
log_api = t14_support.log_api


def instante(hora):
    return datetime.fromisoformat(f"2026-12-04T{hora}-03:00")


@pytest.fixture
def integracion_api(creation_api, monkeypatch):
    class RelojRecepcion:
        now = instante("10:15:59")

        def __init__(self):
            self.lecturas = []

        def __call__(self):
            self.lecturas.append(self.now)
            return self.now

    reloj = RelojRecepcion()

    @contextmanager
    def client():
        import app.main as main

        application = reload(main).app
        registro, = [item for item in application.user_middleware
                     if item.cls.__module__ == "app.sla_http"]
        monkeypatch.setitem(registro.kwargs, "clock", reloj)
        with TestClient(application) as connection:
            yield connection

    return SimpleNamespace(datos=creation_api, reloj=reloj, client=client)


@pytest.mark.parametrize("operacion", ["detalle", "listado"])
@pytest.mark.parametrize("etapa", ["autenticacion", "seleccion", "presentacion"])
@pytest.mark.parametrize("recepcion,fin,inicial,posterior", [
    ("10:15:59", "10:16:01", ("pendiente_en_plazo", "pendiente_en_plazo"),
     ("vencido_sin_completar", "pendiente_en_plazo")),
    ("12:00:59", "12:01:01", ("vencido_sin_completar", "pendiente_en_plazo"),
     ("vencido_sin_completar", "vencido_sin_completar")),
])
def test_r7_r8_r10_referencia_unica_aunque_el_procesamiento_cambie_de_minuto(
    integracion_api, monkeypatch, operacion, etapa, recepcion, fin, inicial, posterior,
):
    import app.tickets as tickets

    api = integracion_api.datos
    reloj = integracion_api.reloj
    creados = {}
    with api.client() as creator:
        for numero in range(2):
            response = creator.post(
                "/tickets", json=payload(prioridad="crítica", cliente="sintetico-t07",
                                         titulo=f"P1 sintético {numero}"),
                headers=headers(api.records["ingeniería"]),
            )
            assert response.status_code == 201
            creado = response.json()
            creados[creado["id"]] = creado

    eventos = []
    fuentes = []

    def avanzar(actual):
        eventos.append(actual)
        if etapa == actual:
            reloj.now = instante(fin)

    # Controlar la fuente temporal de la autenticación, conservando el
    # Authenticator, su instantánea y la comprobación real de permisos/vigencia.
    class FechaAuth(datetime):
        @classmethod
        def now(cls, tz=None):
            avanzar("autenticacion")
            return api.clock.now.astimezone(tz) if tz else api.clock.now.replace(tzinfo=None)

    monkeypatch.setattr("app.auth.datetime", FechaAuth)

    def durante_sql(connection, cursor, statement, parameters, context, executemany):
        if (connection.engine.url.database == api.engine.url.database
                and statement.lstrip().upper().startswith("SELECT")):
            avanzar("seleccion")

    def hitos_ausentes(ticket):
        fuentes.append(str(ticket.id))
        avanzar("presentacion")
        return HitosSLA(None, None)

    monkeypatch.setattr(tickets, "leer_hitos_sla", hitos_ausentes)
    event.listen(Engine, "before_cursor_execute", durante_sql)
    try:
        with integracion_api.client() as client:
            peticiones = 0
            for referencia, situaciones in ((recepcion, inicial), (fin, posterior)):
                rutas = ([f"/tickets/{key}" for key in sorted(creados)]
                         if operacion == "detalle" else ["/tickets?cliente=sintetico-t07"])
                for ruta in rutas:
                    reloj.now = instante(referencia)
                    fuentes.clear()
                    eventos.clear()
                    response = client.get(ruta, headers=headers(api.records["operaciones"]))
                    peticiones += 1
                    assert response.status_code == 200
                    assert len(reloj.lecturas) == peticiones
                    assert reloj.lecturas[-1] == instante(referencia)
                    assert reloj.now == instante(fin)
                    assert eventos[0] == "autenticacion"
                    assert eventos.index("seleccion") < eventos.index("presentacion")
                    if operacion == "listado":
                        assert set(response.json()) == {"items", "total"}
                        assert response.json()["total"] == 2
                        items = response.json()["items"]
                        assert [item["id"] for item in items] == sorted(creados)
                    else:
                        items = [response.json()]
                        assert items[0]["id"] == ruta.rsplit("/", 1)[1]
                    assert fuentes == [item["id"] for item in items]
                    for item in items:
                        assert_detail_fields(item, creados[item["id"]])
                        esperado = {}
                        for nombre, limite, situacion in zip(
                            ("primera_respuesta", "resolucion"),
                            ("10:15:00", "12:00:00"), situaciones, strict=True,
                        ):
                            esperado[nombre] = {"situacion": situacion}
                            if operacion == "detalle":
                                esperado[nombre]["vencimiento"] = instante(limite).isoformat()
                        assert item["sla"] == esperado
    finally:
        event.remove(Engine, "before_cursor_execute", durante_sql)
    por_ronda = 2 if operacion == "detalle" else 1
    assert reloj.lecturas == [instante(recepcion)] * por_ronda + [instante(fin)] * por_ronda


ERROR_INVALIDO = {"detail": {
    "code": "authentication_error", "message": "Se requiere una credencial Bearer válida.",
    "field": None,
}}
ERROR_VENCIDO = {"detail": {
    "code": "authentication_expired", "message": "La credencial de autenticación está vencida.",
    "field": None,
}}


@pytest.mark.parametrize("operacion", ["detalle", "listado"])
@pytest.mark.parametrize("entrada_invalida", [False, True])
@pytest.mark.parametrize("credencial", ["ausente", "invalida", "vencida", "retirada"])
def test_r9_rechazo_exacto_sin_revelar_tickets_ni_sla(
    integracion_api, monkeypatch, operacion, entrada_invalida, credencial,
):
    api = integracion_api.datos
    ticket = next(iter(api.snapshot().values()))
    ruta = (f"/tickets/{'id-invalido-sintetico' if entrada_invalida else ticket['id']}"
            if operacion == "detalle" else "/tickets")
    params = {"page": 0, "prioridad": "invalida"} if entrada_invalida else {}
    record = api.records["ingeniería"]
    auth_headers = headers(record)
    if credencial == "ausente":
        auth_headers = {}
    elif credencial == "invalida":
        auth_headers = {"Authorization": "Bearer token-invalido-sintetico-t07"}
    elif credencial == "vencida":
        api.clock.now = datetime.fromisoformat(record["expires_at"])
    else:
        with integracion_api.client() as anterior:
            assert anterior.get(f"/tickets/{ticket['id']}", headers=auth_headers).status_code == 200
            configure(monkeypatch, [other for other in api.records.values() if other is not record])
            # El proceso vigente conserva su instantánea; el nuevo lifespan la recarga.
            assert anterior.get(f"/tickets/{ticket['id']}", headers=auth_headers).status_code == 200

    lecturas = len(integracion_api.reloj.lecturas)
    with integracion_api.client() as client, api.capture_sql() as sql:
        response = client.get(ruta, params=params, headers=auth_headers)
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json() == (ERROR_VENCIDO if credencial == "vencida" else ERROR_INVALIDO)
    assert sql == []
    assert len(integracion_api.reloj.lecturas) == lecturas + 1


@pytest.mark.parametrize("operacion", ["detalle", "listado"])
def test_r9_r10_expiracion_del_token_no_se_trunca_ni_se_extiende_por_sla(
    integracion_api, monkeypatch, operacion,
):
    api = integracion_api.datos
    with api.client() as creator:
        response = creator.post(
            "/tickets", json=payload(prioridad="crítica", cliente="sintetico-t07-expiracion"),
            headers=headers(api.records["ingeniería"]),
        )
    assert response.status_code == 201
    ticket = response.json()
    # Expiración dentro del minuto SLA incluido, con segundos y microsegundos.
    vencimiento_token = instante("10:15:37.123456")
    record = identity_record("lector-sintetico-t07", "operaciones",
                             issued_at=vencimiento_token - timedelta(hours=24),
                             expires_at=vencimiento_token)
    configure(monkeypatch, [record])
    ruta = (f"/tickets/{ticket['id']}" if operacion == "detalle"
            else "/tickets?cliente=sintetico-t07-expiracion")
    with integracion_api.client() as client:
        for diferencia in (-1, 0, 1):
            api.clock.now = vencimiento_token + timedelta(microseconds=diferencia)
            # Recepción anterior a la expiración en todas las peticiones.
            # Autenticar exige leer su propio reloj, incluso en el mismo minuto.
            integracion_api.reloj.now = instante("10:15:00")
            with api.capture_sql() as sql:
                response = client.get(ruta, headers=headers(record))
            if diferencia < 0:
                assert response.status_code == 200
                items = [response.json()] if operacion == "detalle" else response.json()["items"]
                assert [item["id"] for item in items] == [ticket["id"]]
                for item in items:
                    assert item["sla"]["primera_respuesta"]["situacion"] == "pendiente_en_plazo"
                    assert item["sla"]["resolucion"]["situacion"] == "pendiente_en_plazo"
            else:
                assert response.status_code == 401
                assert response.json() == ERROR_VENCIDO
                assert response.headers["WWW-Authenticate"] == "Bearer"
                assert sql == []
    assert integracion_api.reloj.lecturas == [instante("10:15:00")] * 3


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("operacion", ["detalle", "listado"])
@pytest.mark.parametrize("resultado", ["exito", "validacion", "rechazo"])
def test_r7_r8_r9_consultas_con_sla_conservan_permisos_y_logs_privados(
    integracion_api, log_api, caplog, level, role, operacion, resultado,
):
    api = log_api
    integracion_api.reloj.now = instante("12:01:00") + timedelta(days=2)
    auth_headers = (headers(api.records[role]) if resultado != "rechazo" else
                    {"Authorization": "Bearer " + api.markers["invalid_token"]})
    ruta = f"/tickets/{api.ticket['id']}" if operacion == "detalle" else "/tickets"
    params = {"q": api.markers["query"]} if operacion == "listado" else {}
    if resultado == "validacion":
        if operacion == "detalle":
            ruta = "/tickets/" + api.markers["query"]
        else:
            params["page"] = 0
    with integracion_api.client() as client, api.capture_sql() as sql, service_logs(caplog, level) as logs:
        response = client.get(ruta, params=params, headers=auth_headers)
    assert response.status_code == {"exito": 200, "validacion": 422, "rechazo": 401}[resultado]
    if resultado == "exito":
        items = [response.json()] if operacion == "detalle" else response.json()["items"]
        assert [item["id"] for item in items] == [api.ticket["id"]]
        for item in items:
            assert_detail_fields(item, api.ticket)
            assert set(item["sla"]) == {"primera_respuesta", "resolucion"}
            for plazo in item["sla"].values():
                assert plazo["situacion"] == "vencido_sin_completar"
                assert set(plazo) == ({"situacion", "vencimiento"} if operacion == "detalle"
                                      else {"situacion"})
    else:
        assert sql == []
        assert api.markers["query"] not in response.text
        if resultado == "rechazo":
            assert response.json() == ERROR_INVALIDO
            assert response.headers["WWW-Authenticate"] == "Bearer"
        else:
            assert set(response.json()) == {"detail"}
            errores = response.json()["detail"]
            assert len(errores) == 1
            assert set(errores[0]) == {"code", "message", "field"}
            assert errores[0]["field"] == ("id" if operacion == "detalle" else "page")
    assert_private_logs(api, logs)
