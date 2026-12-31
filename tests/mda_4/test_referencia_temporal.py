"""T04: recepción ASGI; integración con handlers y autenticación en T07.

Contrato interno: el middleware registrado desde app.sla_http acepta clock al
construirse y guarda el instante con zona en request.state.sla_referencia.
Conserva su precisión; el evaluador T03 normaliza al minuto para comparar.
Se obtiene la clase del registro real para comprobar también su instalación,
sin importar un módulo ausente ni incorporar una interfaz de producción en RED.
"""

import asyncio
from datetime import datetime, timedelta, timezone

import pytest
from starlette.requests import Request

from app.main import app


PRIMERA = datetime.fromisoformat("2026-12-29T10:15:59.999999-03:00")
SIGUIENTE = datetime.fromisoformat("2026-12-29T10:16:01-03:00")


class RelojSecuencial:
    def __init__(self, *instantes):
        self.instantes = iter(instantes)
        self.lecturas = 0

    def __call__(self):
        self.lecturas += 1
        return next(self.instantes)


def registro_sla():
    registros = [
        registro for registro in app.user_middleware
        if registro.cls.__module__ == "app.sla_http"
    ]
    assert len(registros) == 1, "Falta registrar el middleware ASGI de recepción SLA"
    return registros[0]


def construir(destino, reloj):
    registro = registro_sla()
    return registro.cls(destino, *registro.args, **{**registro.kwargs, "clock": reloj})


def scope_http(**campos):
    return {
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
        "method": "GET", "scheme": "http", "path": "/sonda-sintetica",
        "raw_path": b"/sonda-sintetica", "query_string": b"", "headers": [],
        "server": ("testserver", 80), "client": ("127.0.0.1", 12345),
        **campos,
    }


async def no_recibir():
    pytest.fail("La captura debe ocurrir antes de leer el cuerpo de la petición")


async def no_enviar(mensaje):
    pytest.fail(f"El middleware no debe generar mensajes propios: {mensaje['type']}")


def test_r10_aplicacion_captura_referencia_antes_del_router(monkeypatch):
    observados = []

    async def observar(scope, receive, send):
        observados.append(dict(scope.get("state", {})))

    # Sonda solo de pruebas en el punto de entrada del router; conserva el
    # registro productivo, sin agregar middleware ni modificar sus opciones.
    monkeypatch.setattr(app, "router", observar)
    monkeypatch.setattr(app, "middleware_stack", None)
    antes = datetime.now(timezone.utc)
    asyncio.run(app(scope_http(), no_recibir, no_enviar))
    despues = datetime.now(timezone.utc)

    assert len(observados) == 1
    assert "sla_referencia" in observados[0], "La petición llega al router sin referencia SLA"
    referencia = observados[0]["sla_referencia"]
    assert referencia.utcoffset() == timedelta(0)
    assert antes <= referencia <= despues


def test_middleware_de_recepcion_registrado_una_sola_vez():
    registro_sla()


@pytest.mark.parametrize("con_estado", [False, True], ids=["sin-state", "state-existente"])
def test_r10_una_lectura_al_recibir_scope_y_referencia_propia_por_peticion(con_estado):
    reloj = RelojSecuencial(PRIMERA, SIGUIENTE)
    observados = []

    async def observar(scope, receive, send):
        referencia = Request(scope).state.sla_referencia
        observados.append(referencia)
        assert reloj.lecturas == len(observados)
        # Lecturas posteriores del estado no vuelven a consultar el reloj.
        assert Request(scope).state.sla_referencia is referencia
        assert receive is no_recibir
        assert send is no_enviar

    middleware = construir(observar, reloj)
    sondas = [object(), object()]
    estados = [{"sonda": sonda} for sonda in sondas]
    scopes = [scope_http(**({"state": estado} if con_estado else {})) for estado in estados]

    async def ejecutar():
        for scope in scopes:
            await middleware(scope, no_recibir, no_enviar)

    asyncio.run(ejecutar())

    assert observados == [PRIMERA, SIGUIENTE]
    assert reloj.lecturas == 2
    assert scopes[0]["state"] is not scopes[1]["state"]
    assert Request(scopes[0]).state.sla_referencia == PRIMERA
    if con_estado:
        for scope, estado, sonda in zip(scopes, estados, sondas, strict=True):
            assert scope["state"] is estado
            assert estado["sonda"] is sonda
            assert set(estado) == {"sonda", "sla_referencia"}


def test_r10_peticiones_solapadas_conservan_su_referencia():
    reloj = RelojSecuencial(PRIMERA, SIGUIENTE)
    observados = {}

    async def ejecutar():
        primera_en_router = asyncio.Event()
        segunda_en_router = asyncio.Event()

        async def observar(scope, receive, send):
            if scope["path"] == "/primera":
                primera_en_router.set()
                await segunda_en_router.wait()
            else:
                segunda_en_router.set()
            observados[scope["path"]] = Request(scope).state.sla_referencia

        middleware = construir(observar, reloj)
        primera = asyncio.create_task(middleware(scope_http(path="/primera"), no_recibir, no_enviar))
        await primera_en_router.wait()
        await middleware(scope_http(path="/segunda"), no_recibir, no_enviar)
        await primera

    asyncio.run(asyncio.wait_for(ejecutar(), timeout=5))

    assert observados == {"/primera": PRIMERA, "/segunda": SIGUIENTE}
    assert reloj.lecturas == 2


@pytest.mark.parametrize("tipo", ["lifespan", "websocket"])
@pytest.mark.parametrize("con_estado", [False, True], ids=["sin-state", "state-existente"])
def test_scopes_no_http_pasan_intactos_sin_consultar_reloj(tipo, con_estado):
    reloj = RelojSecuencial()
    sonda = object()
    estado = {"sonda": sonda}
    scope = {"type": tipo, **({"state": estado} if con_estado else {})}
    original = dict(scope)
    observados = []

    async def observar(actual, receive, send):
        assert actual is scope
        assert receive is no_recibir
        assert send is no_enviar
        observados.append(actual)

    asyncio.run(construir(observar, reloj)(scope, no_recibir, no_enviar))

    assert observados == [original]
    assert scope == original
    assert estado == {"sonda": sonda}
    assert reloj.lecturas == 0


def test_mensajes_asgi_y_excepciones_del_destino_se_conservan():
    reloj = RelojSecuencial(PRIMERA)
    entrada = {"type": "http.request", "body": b"sintetico", "more_body": False}
    salida = {"type": "http.response.start", "status": 204, "headers": []}
    error = RuntimeError("error sintético del destino")
    enviados = []

    async def recibir():
        return entrada

    async def enviar(mensaje):
        enviados.append(mensaje)

    async def destino(scope, receive, send):
        assert reloj.lecturas == 1
        assert Request(scope).state.sla_referencia == PRIMERA
        assert await receive() is entrada
        await send(salida)
        raise error

    middleware = construir(destino, reloj)
    with pytest.raises(RuntimeError) as capturado:
        asyncio.run(middleware(scope_http(), recibir, enviar))

    assert capturado.value is error
    assert len(enviados) == 1
    assert enviados[0] is salida
    assert reloj.lecturas == 1
