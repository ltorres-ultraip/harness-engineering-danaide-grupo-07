"""T10: contratos SLA reales y mismos oráculos en PostgreSQL y SQLite."""

from contextlib import contextmanager
from datetime import datetime, timedelta
from importlib import reload
from types import SimpleNamespace
from uuid import UUID

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, event, inspect, select, text
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import Session

from app.models import Ticket
from app.schemas import TicketCreate
from t04_support import configure
from t15_support import Database, headers, identities


pytestmark = pytest.mark.postgres

PENDIENTE = "pendiente_en_plazo"
VENCIDO = "vencido_sin_completar"
CREACION = "2026-12-04T10:00:00-03:00"
PLAZOS = (
    ("crítica", "10:15:00", "2026-12-04T12:00:00-03:00"),
    ("alta", "11:00:00", "2026-12-04T14:00:00-03:00"),
    ("media", "14:00:00", "2026-12-05T10:00:00-03:00"),
    ("baja", "18:00:00", "2026-12-07T10:00:00-03:00"),
)


def instante(value):
    return datetime.fromisoformat(value)


def ticket_esperado(numero, **changes):
    return {
        "id": str(UUID(int=numero)), "cliente": "cliente-sintetico-Ñ-100%",
        "categoria": "Straße_RED\\", "prioridad": "crítica",
        "titulo": "Σ sintético T10", "descripcion": "ς exclusivamente sintética.",
        "fecha_creacion": CREACION, "estado": "abierto",
        "nivel_soporte": 1, "asignacion": None, **changes,
    }


def insertar(database, esperado, *, origen=None):
    # La fábrica real trunca el reloj; el tipo SQL convierte a UTC al persistir.
    payload = {name: esperado[name] for name in TicketCreate.model_fields}
    row = Ticket.from_create(TicketCreate(**payload), clock=lambda: (
        origen if origen is not None else instante(esperado["fecha_creacion"])
    ))
    row.id = UUID(esperado["id"])
    row.estado = esperado["estado"]
    row.nivel_soporte = esperado["nivel_soporte"]
    row.asignacion = esperado["asignacion"]
    with Session(database.engine) as writer, writer.begin():
        writer.add(row)


def snapshot(database):
    columnas = {column["name"] for column in inspect(database.engine).get_columns("tickets")}
    with Session(database.engine) as reader:
        filas = reader.execute(select(Ticket.__table__).order_by(Ticket.id)).mappings().all()
        assert all(set(fila) == columnas for fila in filas)
        return {str(fila["id"]): dict(fila) for fila in filas}


def snapshot_json(database):
    return {key: {**row, "id": key, "fecha_creacion": row["fecha_creacion"].isoformat()}
            for key, row in snapshot(database).items()}


def con_sla(esperado, respuesta, resolucion, *, limites=None):
    sla = {"primera_respuesta": {"situacion": respuesta},
           "resolucion": {"situacion": resolucion}}
    if limites is not None:
        for nombre, limite in zip(sla, limites, strict=True):
            sla[nombre]["vencimiento"] = limite
    return {**esperado, "sla": sla}


@pytest.fixture
def motores_api(pg_database, tmp_path, monkeypatch):
    url = make_url(f"sqlite+pysqlite:///{tmp_path / 't10.sqlite3'}")
    engine = create_engine(url, hide_parameters=True)
    sqlite = Database(engine, url)
    motores = (pg_database, sqlite)
    records = identities()
    configure(monkeypatch, records)
    reloj = SimpleNamespace(now=instante("2026-12-04T10:15:59.999999-03:00"), lecturas=0)

    def clock():
        reloj.lecturas += 1
        return reloj.now

    @contextmanager
    def client(database):
        import app.main as main

        monkeypatch.setenv("DATABASE_URL", database.url.render_as_string(hide_password=False))
        application = reload(main).app
        registro, = [item for item in application.user_middleware
                     if item.cls.__module__ == "app.sla_http"]
        monkeypatch.setitem(registro.kwargs, "clock", clock)
        with TestClient(application) as connection:
            yield connection

    @contextmanager
    def sql(database, avance):
        sentencias = []

        def capture(connection, cursor, statement, parameters, context, executemany):
            if connection.engine.url == database.url:
                sentencias.append(statement)
                if avance is not None:
                    reloj.now = avance

        event.listen(Engine, "before_cursor_execute", capture)
        try:
            yield sentencias
        finally:
            event.remove(Engine, "before_cursor_execute", capture)

    def get(database, connection, path, role, *, cantidad, params=None, avance=None):
        lecturas = reloj.lecturas
        with sql(database, avance) as sentencias:
            response = connection.get(path, params=params, headers=headers(records[role]))
        assert response.status_code == 200, response.text
        assert reloj.lecturas == lecturas + 1
        # Exigir solo SELECT detecta también escrituras posteriormente revertidas.
        assert len(sentencias) == cantidad, sentencias
        assert all(statement.lstrip().split(None, 1)[0].upper() == "SELECT"
                   for statement in sentencias), sentencias
        return response.json()

    try:
        for database in motores:
            assert inspect(database.engine).get_table_names() == []
            database.migrate()
            with database.engine.connect() as connection:
                assert connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == (
                    "0001_create_tickets"
                )
        yield SimpleNamespace(motores=motores, client=client, get=get, reloj=reloj, records=records)
    finally:
        engine.dispose()


@pytest.mark.parametrize("role", [0, 1, 2])
@pytest.mark.parametrize("prioridad,respuesta,resolucion", PLAZOS)
def test_r1_r7_r10_r11_r12_conversion_y_limites_de_tickets_antiguos(
    motores_api, role, prioridad, respuesta, resolucion,
):
    api = motores_api
    limites = (f"2026-12-04T{respuesta}-03:00", resolucion)
    esperado = ticket_esperado(1, prioridad=prioridad, nivel_soporte=role + 1,
                              estado="cerrado", asignacion="agente-sintetico-t10")
    # Tres representaciones del mismo instante con segundos: no dependen del host.
    origen = instante(("2026-12-04T13:00:59.999999Z", "2026-12-04T10:00:59.999999-03:00",
                       "2026-12-04T18:30:59.999999+05:30")[role])
    resultados = []
    for database in api.motores:
        insertar(database, esperado, origen=origen)
        assert snapshot_json(database) == {esperado["id"]: esperado}
        with database.engine.connect() as connection:
            if database.engine.dialect.name == "postgresql":
                raw = connection.execute(text(
                    "SELECT fecha_creacion AT TIME ZONE 'UTC' FROM tickets"
                )).scalar_one()
            else:
                raw = instante(connection.execute(text("SELECT fecha_creacion FROM tickets")).scalar_one())
            assert raw == datetime(2026, 12, 4, 13, 0)
        antes = snapshot(database)
        cuerpos = []
        with api.client(database) as client:
            for referencia, situaciones in (
                (instante(limites[0]) - timedelta(minutes=1), (PENDIENTE, PENDIENTE)),
                (instante(limites[0]).replace(second=59, microsecond=999999), (PENDIENTE, PENDIENTE)),
                (instante(limites[0]) + timedelta(minutes=1), (VENCIDO, PENDIENTE)),
                (instante(limites[1]).replace(second=59, microsecond=999999), (VENCIDO, PENDIENTE)),
                (instante(limites[1]) + timedelta(minutes=1), (VENCIDO, VENCIDO)),
                (instante("2027-01-04T10:00:00-03:00"), (VENCIDO, VENCIDO)),
            ):
                api.reloj.now = referencia
                for _ in range(2):
                    body = api.get(database, client, f"/tickets/{esperado['id']}", role, cantidad=1)
                    assert body == con_sla(esperado, *situaciones, limites=limites)
                    cuerpos.append(body)
                assert snapshot(database) == antes
        # Nuevo lifespan y conexiones: la fecha original y los plazos se conservan.
        with api.client(database) as client:
            body = api.get(database, client, f"/tickets/{esperado['id']}", role, cantidad=1)
            assert body == con_sla(esperado, VENCIDO, VENCIDO, limites=limites)
        assert snapshot(database) == antes
        resultados.append(cuerpos)
    assert resultados[0] == resultados[1]


@pytest.mark.parametrize("role", [0, 2])
@pytest.mark.parametrize("prioridad,respuesta,resolucion", PLAZOS)
def test_r1_r7_r8_r12_r13_post_conservado_y_get_enriquecidos(
    motores_api, monkeypatch, role, prioridad, respuesta, resolucion,
):
    api = motores_api

    class FechaCreacion(datetime):
        @classmethod
        def now(cls, tz=None):
            now = instante("2026-12-04T13:00:59.999999Z")
            return now.astimezone(tz) if tz else now.replace(tzinfo=None)

    # Solo reloj de creación; autenticación real conserva su reloj independiente.
    monkeypatch.setattr("app.models.datetime", FechaCreacion)
    payload = {name: ticket_esperado(1, prioridad=prioridad)[name] for name in TicketCreate.model_fields}
    cuerpos = []
    for database in api.motores:
        api.reloj.now = instante("2026-12-04T10:15:59.999999-03:00")
        with api.client(database) as client:
            response = client.post("/tickets", json=payload, headers=headers(api.records[role]))
            assert response.status_code == 201, response.text
            creado = response.json()
            identificador = UUID(creado["id"])
            assert identificador.version == 4
            esperado = ticket_esperado(identificador.int, prioridad=prioridad)
            assert creado == esperado  # Claves/tipos anteriores, sin SLA.
            assert type(creado["nivel_soporte"]) is int
            assert snapshot_json(database) == {creado["id"]: esperado}
            antes = snapshot(database)
            detalle = api.get(database, client, f"/tickets/{creado['id']}", role, cantidad=1)
            assert detalle == con_sla(esperado, PENDIENTE, PENDIENTE,
                                     limites=(f"2026-12-04T{respuesta}-03:00", resolucion))
            listado = api.get(database, client, "/tickets", role, cantidad=2)
            assert listado == {"items": [con_sla(esperado, PENDIENTE, PENDIENTE)], "total": 1}
            rechazo = client.post("/tickets", json={**payload, "sla": {}}, headers=headers(api.records[role]))
            assert rechazo.status_code == 422
            assert any(error["field"] == "sla" for error in rechazo.json()["detail"])
            assert snapshot(database) == antes
            # El único dato aleatorio es el UUID; el resto del contrato coincide.
            cuerpos.append({**creado, "id": "UUID-generado"})
    assert cuerpos[0] == cuerpos[1]


@pytest.mark.parametrize("role", [0, 1, 2])
def test_r8_r10_r11_r12_filtros_unicode_orden_y_paginacion(motores_api, role):
    api = motores_api
    esperados = {n: ticket_esperado(n, fecha_creacion=f"2026-12-04T10:0{(n - 1) // 3}:00-03:00")
                 for n in range(1, 10)}
    distractores = (
        {"cliente": "otro cliente"}, {"categoria": "otra categoría"}, {"prioridad": "alta"},
        {"fecha_creacion": "2026-12-04T09:59:00-03:00"},
        {"fecha_creacion": "2026-12-04T10:03:00-03:00"},
        {"titulo": "otro título", "descripcion": "otra descripción"},
    )
    params = dict(cliente="Ñ-100%", categoria="STRASSE_RED\\", prioridad="crítica", q="σ",
                  desde="2026-12-04T13:00:59Z", hasta="2026-12-04T10:02:45-03:00")
    orden = [7, 8, 9, 4, 5, 6, 1, 2, 3]
    resultados = []
    for database in api.motores:
        for esperado in esperados.values():
            insertar(database, esperado)
        for numero, cambios in enumerate(distractores, start=10):
            insertar(database, ticket_esperado(numero, **cambios))
        antes = snapshot(database)
        api.reloj.now = instante("2026-12-04T10:16:00-03:00")
        cuerpos, vistos = [], []
        with api.client(database) as client:
            for page, size in ((1, 4), (2, 4), (3, 4), (4, 4), (1, 1), (1, 100)):
                numeros = orden[(page - 1) * size:page * size]
                body = api.get(database, client, "/tickets", role, cantidad=2 if numeros else 1,
                               params={**params, "page": page, "page_size": size})
                assert body == {"items": [con_sla(esperados[n], VENCIDO if n <= 3 else PENDIENTE,
                                                 PENDIENTE) for n in numeros], "total": 9}
                if size == 4:
                    vistos.extend(item["id"] for item in body["items"])
                cuerpos.append(body)
                assert snapshot(database) == antes
            assert vistos == [esperados[n]["id"] for n in orden]
            assert len(set(vistos)) == 9
            vacio = api.get(database, client, "/tickets", role, cantidad=1,
                           params={**params, "q": "sin-coincidencias-t10"})
            assert vacio == {"items": [], "total": 0}
        assert snapshot(database) == antes
        resultados.append(cuerpos)
    assert resultados[0] == resultados[1]


@pytest.mark.parametrize("role", [0, 1, 2])
@pytest.mark.parametrize("operacion", ["detalle", "listado"])
def test_r7_r8_r10_r12_referencia_unica_aunque_sql_cruce_el_limite(motores_api, role, operacion):
    api = motores_api
    esperados = [ticket_esperado(n) for n in (1, 2)]
    resultados = []
    for database in api.motores:
        for esperado in esperados:
            insertar(database, esperado)
        antes = snapshot(database)
        cuerpos = []
        with api.client(database) as client:
            for recepcion, avance, situaciones in (
                ("10:15:59.999999", "10:16:01", (PENDIENTE, PENDIENTE)),
                ("10:16:01", "10:16:01", (VENCIDO, PENDIENTE)),
                ("12:00:59.999999", "12:01:01", (VENCIDO, PENDIENTE)),
                ("12:01:01", "12:01:01", (VENCIDO, VENCIDO)),
            ):
                api.reloj.now = instante(f"2026-12-04T{recepcion}-03:00")
                path = f"/tickets/{esperados[0]['id']}" if operacion == "detalle" else "/tickets"
                body = api.get(database, client, path, role, cantidad=1 if operacion == "detalle" else 2,
                               avance=instante(f"2026-12-04T{avance}-03:00"))
                if operacion == "detalle":
                    assert body == con_sla(esperados[0], *situaciones, limites=(
                        "2026-12-04T10:15:00-03:00", "2026-12-04T12:00:00-03:00"))
                else:
                    assert body == {"items": [con_sla(item, *situaciones) for item in esperados], "total": 2}
                assert api.reloj.now == instante(f"2026-12-04T{avance}-03:00")
                assert snapshot(database) == antes
                cuerpos.append(body)
        assert snapshot(database) == antes
        resultados.append(cuerpos)
    assert resultados[0] == resultados[1]
