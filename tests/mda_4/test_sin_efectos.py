"""T09: lecturas SLA sin escrituras ni consultas adicionales por ticket."""

from datetime import datetime
from itertools import product
from types import SimpleNamespace
from uuid import UUID

import pytest
from sqlalchemy import inspect, select
from sqlalchemy.orm import Session

from app.models import Ticket
from t04_support import ROLES
from t06_support import headers


CLIENTE = "cliente-sintetico-t09"
PENDIENTE = "pendiente_en_plazo"
VENCIDO = "vencido_sin_completar"
FRONTERAS = (
    ("10:15:59.999999", PENDIENTE, PENDIENTE),
    ("10:16:00", VENCIDO, PENDIENTE),
    ("12:00:59.999999", VENCIDO, PENDIENTE),
    ("12:01:00", VENCIDO, VENCIDO),
)


def instante(hora):
    return datetime.fromisoformat(f"2026-12-04T{hora}-03:00")


@pytest.fixture
def lecturas_api(sla_api):
    api = sla_api.datos
    esperados = {}
    variantes = product((1, 2, 3), ("abierto", "cerrado"), (None, "agente-sintetico-t09"))
    with Session(api.engine) as writer, writer.begin():
        for numero, (nivel, estado, asignacion) in enumerate(variantes, start=1):
            fila = dict(
                id=UUID(int=numero), cliente=CLIENTE, categoria="Red sintética T09",
                prioridad="crítica", titulo=f"Ticket sintético T09 {numero}",
                descripcion="Descripción exclusivamente sintética T09.",
                fecha_creacion=instante("10:00:00"), nivel_soporte=nivel,
                estado=estado, asignacion=asignacion,
            )
            writer.add(Ticket(**fila))
            esperados[str(fila["id"])] = {
                **fila, "id": str(fila["id"]),
                "fecha_creacion": "2026-12-04T10:00:00-03:00",
            }

    columnas = {columna["name"] for columna in inspect(api.engine).get_columns("tickets")}

    def snapshot():
        # Leer TODAS las columnas con Core, sin DTO ni objetos de la sesión HTTP.
        # Cada invocación abre y cierra una sesión/transacción independiente.
        with Session(api.engine) as reader:
            filas = reader.execute(select(Ticket.__table__).order_by(Ticket.id)).mappings().all()
            assert filas
            assert all(set(fila) == columnas for fila in filas)
            return {str(fila["id"]): dict(fila) for fila in filas}

    antes = snapshot()
    # Incluye también el ticket previo de otra prioridad/cliente, que no se lista.
    assert len(antes) == 13
    assert {key: {
        **antes[key], "id": key,
        "fecha_creacion": antes[key]["fecha_creacion"].isoformat(),
    } for key in esperados} == esperados
    return SimpleNamespace(
        http=sla_api, datos=api, esperados=esperados, antes=antes, snapshot=snapshot,
    )


def comprobar_sql_lectura(sql, cantidad):
    # Exigir solo SELECT detecta también escrituras que luego se revierten y DDL.
    assert sql, "La captura debe observar el acceso real a persistencia"
    assert all(sentencia.lstrip().split(None, 1)[0].upper() == "SELECT"
               for sentencia in sql), sql
    assert len(sql) == cantidad, sql


def comprobar_ticket(item, esperado, respuesta, resolucion, *, detalle):
    sla = {}
    for nombre, limite, situacion in zip(
        ("primera_respuesta", "resolucion"), ("10:15:00", "12:00:00"),
        (respuesta, resolucion), strict=True,
    ):
        sla[nombre] = {"situacion": situacion}
        if detalle:
            sla[nombre]["vencimiento"] = f"2026-12-04T{limite}-03:00"
    assert item == {**esperado, "sla": sla}


@pytest.mark.parametrize("role", ROLES)
def test_r7_r10_r12_detalle_repetido_conserva_todas_las_columnas_sin_escribir(lecturas_api, role):
    api = lecturas_api
    with api.http.client() as client:
        for referencia, respuesta, resolucion in FRONTERAS:
            api.http.referencia.now = instante(referencia)
            for _ in range(2):
                for key, esperado in api.esperados.items():
                    with api.datos.capture_sql() as sql:
                        response = client.get(f"/tickets/{key}",
                                              headers=headers(api.datos.records[role]))
                    assert response.status_code == 200, response.text
                    comprobar_sql_lectura(sql, 1)
                    comprobar_ticket(response.json(), esperado, respuesta, resolucion, detalle=True)
                assert api.snapshot() == api.antes
    assert api.snapshot() == api.antes


@pytest.mark.parametrize("role", ROLES)
def test_r8_r10_r12_listado_repetido_conserva_todas_las_columnas_sin_escribir(lecturas_api, role):
    api = lecturas_api
    with api.http.client() as client:
        for referencia, respuesta, resolucion in FRONTERAS:
            api.http.referencia.now = instante(referencia)
            for _ in range(2):
                with api.datos.capture_sql() as sql:
                    response = client.get(
                        "/tickets", params={"cliente": CLIENTE, "page_size": 100},
                        headers=headers(api.datos.records[role]),
                    )
                assert response.status_code == 200, response.text
                comprobar_sql_lectura(sql, 2)
                body = response.json()
                assert set(body) == {"items", "total"}
                assert body["total"] == len(api.esperados)
                assert [item["id"] for item in body["items"]] == list(api.esperados)
                for item, esperado in zip(body["items"], api.esperados.values(), strict=True):
                    comprobar_ticket(item, esperado, respuesta, resolucion, detalle=False)
                assert api.snapshot() == api.antes
    assert api.snapshot() == api.antes


@pytest.mark.parametrize("role", ROLES)
def test_r8_r12_coste_sql_constante_con_paginas_de_distinto_tamano(lecturas_api, role):
    api = lecturas_api
    ids = list(api.esperados)
    cantidades = []
    with api.http.client() as client:
        for referencia, respuesta, resolucion in (FRONTERAS[0], FRONTERAS[-1]):
            api.http.referencia.now = instante(referencia)
            for _ in range(2):
                for page, size in ((1, 1), (1, 5), (1, 12), (1, 100), (2, 5)):
                    with api.datos.capture_sql() as sql:
                        response = client.get(
                            "/tickets", params={"cliente": CLIENTE, "page": page, "page_size": size},
                            headers=headers(api.datos.records[role]),
                        )
                    assert response.status_code == 200, response.text
                    comprobar_sql_lectura(sql, 2)
                    cantidades.append(len(sql))
                    body = response.json()
                    assert set(body) == {"items", "total"}
                    assert body["total"] == len(ids)
                    assert [item["id"] for item in body["items"]] == ids[(page - 1) * size:page * size]
                    for item in body["items"]:
                        comprobar_ticket(item, api.esperados[item["id"]], respuesta, resolucion,
                                         detalle=False)
                    assert api.snapshot() == api.antes
                # Las salidas vacías solo necesitan el conteo, sin enriquecer filas.
                for params, total in (({"cliente": CLIENTE, "page": 20}, len(ids)),
                                      ({"cliente": "cliente-sin-coincidencias-t09"}, 0)):
                    with api.datos.capture_sql() as sql:
                        response = client.get("/tickets", params=params,
                                              headers=headers(api.datos.records[role]))
                    assert response.status_code == 200, response.text
                    comprobar_sql_lectura(sql, 1)
                    assert response.json() == {"items": [], "total": total}
                    assert api.snapshot() == api.antes
    assert cantidades == [2] * 20
    assert api.snapshot() == api.antes
