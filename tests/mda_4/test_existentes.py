"""T08: tickets de MDA-1, migración real y plazos ajenos al despliegue."""

from contextlib import contextmanager
from datetime import datetime, timedelta
from importlib import reload
from itertools import product
from types import SimpleNamespace
from uuid import UUID

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import inspect, select, text
from sqlalchemy.orm import Session

from app.models import Ticket
from app.schemas import TicketDetail
from app.tickets import leer_hitos_sla
from t03_support import migrate_database
from t04_support import ISSUED_AT, ControlledClock, configure, identity_record
from t06_support import headers


CREACION = "2026-12-04T10:00:00-03:00"
PLAZOS = [
    ("crítica", "2026-12-04T10:15:00-03:00", "2026-12-04T12:00:00-03:00"),
    ("alta", "2026-12-04T11:00:00-03:00", "2026-12-04T14:00:00-03:00"),
    ("media", "2026-12-04T14:00:00-03:00", "2026-12-05T10:00:00-03:00"),
    ("baja", "2026-12-04T18:00:00-03:00", "2026-12-07T10:00:00-03:00"),
]
PENDIENTE = "pendiente_en_plazo"
VENCIDO = "vencido_sin_completar"


@pytest.fixture
def existentes_api(db_session, monkeypatch):
    engine = db_session.get_bind()
    assert inspect(engine).get_table_names() == []
    # Crear exclusivamente con Alembic, sin metadata.create_all ni backfill.
    migrate_database(engine)
    with engine.connect() as connection:
        assert connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == (
            "0001_create_tickets"
        )
    record = identity_record("lector-sintetico-t08", "operaciones")
    configure(monkeypatch, [record])
    monkeypatch.setenv("DATABASE_URL", str(engine.url))

    class FechaAuth(datetime):
        @classmethod
        def now(cls, tz=None):
            now = ISSUED_AT + timedelta(hours=1)
            return now.astimezone(tz) if tz else now.replace(tzinfo=None)

    monkeypatch.setattr("app.auth.datetime", FechaAuth)
    referencia = ControlledClock(datetime.fromisoformat("2026-12-30T10:00:00-03:00"))

    def insertar(numero, prioridad, nivel=1, estado="abierto", asignacion=None):
        esperado = {
            "id": str(UUID(int=numero)), "cliente": "cliente-sintetico-t08",
            "categoria": "Red sintética", "prioridad": prioridad,
            "titulo": "Ticket existente sintético", "descripcion": "Datos sintéticos T08.",
            "fecha_creacion": CREACION, "nivel_soporte": nivel,
            "estado": estado, "asignacion": asignacion,
        }
        with Session(engine) as writer, writer.begin():
            writer.add(Ticket(**{
                **esperado, "id": UUID(esperado["id"]),
                "fecha_creacion": datetime.fromisoformat(CREACION),
            }))
        return esperado

    @contextmanager
    def client():
        import app.main as main

        application = reload(main).app
        registro, = [item for item in application.user_middleware
                     if item.cls.__module__ == "app.sla_http"]
        monkeypatch.setitem(registro.kwargs, "clock", referencia)
        with TestClient(application) as connection:
            yield connection

    def leer_desde_sesion_nueva():
        with Session(engine) as reader:
            resultado = {}
            for ticket in reader.scalars(select(Ticket).order_by(Ticket.id)):
                # Adaptador productivo intacto: incluso cerrado/asignado no hay hitos.
                hitos = leer_hitos_sla(ticket)
                assert hitos.primera_respuesta is None
                assert hitos.resolucion is None
                resultado[str(ticket.id)] = TicketDetail.model_validate(
                    ticket, from_attributes=True,
                ).model_dump(mode="json")
            return resultado

    return SimpleNamespace(
        insertar=insertar, client=client, referencia=referencia,
        leer=leer_desde_sesion_nueva, headers=headers(record),
    )


@pytest.mark.parametrize("operacion", ["detalle", "listado"])
@pytest.mark.parametrize("prioridad,respuesta,resolucion", PLAZOS)
def test_r1_r3_r4_r11_existentes_sin_extension_ni_hitos_inferidos(
    existentes_api, operacion, prioridad, respuesta, resolucion,
):
    api = existentes_api
    # Todas las combinaciones ya existen ANTES del primer lifespan MDA-4.
    variantes = product((1, 2, 3), ("abierto", "cerrado"), (None, "agente-sintetico-t08"))
    esperados = {}
    for numero, (nivel, estado, asignacion) in enumerate(variantes, start=1):
        ticket = api.insertar(numero, prioridad, nivel, estado, asignacion)
        esperados[ticket["id"]] = ticket
    assert api.leer() == esperados

    def comprobar(client, situaciones):
        if operacion == "detalle":
            items = []
            for identificador in esperados:
                response = client.get(f"/tickets/{identificador}", headers=api.headers)
                assert response.status_code == 200, response.text
                assert response.json()["id"] == identificador
                items.append(response.json())
        else:
            response = client.get("/tickets", params={"page_size": 100}, headers=api.headers)
            assert response.status_code == 200, response.text
            body = response.json()
            assert set(body) == {"items", "total"}
            assert body["total"] == len(esperados)
            items = body["items"]
        assert [item["id"] for item in items] == list(esperados)
        for item in items:
            sla = {}
            for nombre, limite, situacion in zip(
                ("primera_respuesta", "resolucion"), (respuesta, resolucion),
                situaciones, strict=True,
            ):
                sla[nombre] = {"situacion": situacion}
                if operacion == "detalle":
                    sla[nombre]["vencimiento"] = limite
            # Campos previos y SLA exactos; esperado independiente del evaluador.
            assert item == {**esperados[item["id"]], "sla": sla}

    with api.client() as client:
        # Misma creación/prioridad, insertada DESPUÉS de iniciar el servicio.
        posterior = api.insertar(13, prioridad)
        assert posterior == {**esperados[str(UUID(int=1))], "id": str(UUID(int=13))}
        esperados[posterior["id"]] = posterior
        assert api.leer() == esperados
        limite_respuesta = datetime.fromisoformat(respuesta)
        limite_resolucion = datetime.fromisoformat(resolucion)
        for referencia, situaciones in (
            (limite_respuesta - timedelta(minutes=1), (PENDIENTE, PENDIENTE)),
            (limite_respuesta.replace(second=59, microsecond=999999), (PENDIENTE, PENDIENTE)),
            (limite_respuesta + timedelta(minutes=1), (VENCIDO, PENDIENTE)),
            (limite_resolucion - timedelta(minutes=1), (VENCIDO, PENDIENTE)),
            (limite_resolucion.replace(second=59, microsecond=999999), (VENCIDO, PENDIENTE)),
            (limite_resolucion + timedelta(minutes=1), (VENCIDO, VENCIDO)),
        ):
            api.referencia.now = referencia
            comprobar(client, situaciones)

    # Otra instancia/motor y sesiones nuevas, semanas después: ningún reinicio.
    api.referencia.now = datetime.fromisoformat("2026-12-30T10:00:00-03:00")
    with api.client() as client:
        comprobar(client, (VENCIDO, VENCIDO))
    assert api.leer() == esperados
