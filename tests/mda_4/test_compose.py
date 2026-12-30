"""T12: contratos SLA por HTTP real contra el proyecto Compose sintético."""

from datetime import datetime, timedelta
import json
from uuid import UUID
from zoneinfo import ZoneInfo

import pytest

from t15_support import headers, payload


pytestmark = pytest.mark.compose

ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")
CAMPOS = {
    "cliente", "categoria", "prioridad", "titulo", "descripcion", "id",
    "fecha_creacion", "estado", "nivel_soporte", "asignacion",
}
PLAZOS = (
    ("crítica", timedelta(minutes=15), timedelta(hours=2)),
    ("alta", timedelta(hours=1), timedelta(hours=4)),
    ("media", timedelta(hours=4), timedelta(hours=24)),
    ("baja", timedelta(hours=8), timedelta(hours=72)),
)
RESUMEN = {
    "primera_respuesta": {"situacion": "pendiente_en_plazo"},
    "resolucion": {"situacion": "pendiente_en_plazo"},
}


def snapshot(stack):
    # Otra conexión al PostgreSQL desplegado: todas las columnas, sin usar DTOs.
    rows = json.loads(stack.sql(
        "SELECT COALESCE(json_agg(t ORDER BY t.id), '[]'::json) FROM tickets AS t"
    ))
    return {
        row["id"]: {
            **row,
            "fecha_creacion": datetime.fromisoformat(row["fecha_creacion"])
            .astimezone(ARGENTINA).isoformat(),
        }
        for row in rows
    }


def test_r7_r8_r13_contratos_http_y_persistencia_desplegados(compose_stack):
    stack = compose_stack
    assert stack.run("config", "--quiet").returncode == 0
    assert snapshot(stack) == {}
    creados, detalles = {}, {}

    # Creaciones reales; el menor plazo es de 15 minutos. No se controla el
    # reloj remoto ni se espera a un vencimiento para probar estos contratos.
    for index, (prioridad, respuesta, resolucion) in enumerate(PLAZOS):
        sent = payload(
            cliente="cliente-sintetico-t12", categoria="Red sintética T12",
            prioridad=prioridad, titulo=f" T12 sintético ñ {index} ",
            descripcion=f"Descripción exclusivamente sintética T12 {index}.",
        )
        # Ambos roles con permiso crean; los tres roles consultan luego.
        autor = stack.settings.records[0 if index % 2 == 0 else 2]
        response = stack.request("POST", "/tickets", json=sent, headers=headers(autor))
        assert response.status_code == 201, response.text
        body = response.json()
        assert set(body) == CAMPOS  # POST no admite SLA ni otros campos nuevos.
        assert all(type(body[name]) is str for name in CAMPOS - {"nivel_soporte", "asignacion"})
        assert type(body["nivel_soporte"]) is int
        assert UUID(body["id"]).version == 4
        creacion = datetime.fromisoformat(body["fecha_creacion"])
        assert creacion.utcoffset() == timedelta(hours=-3)
        assert (creacion.second, creacion.microsecond) == (0, 0)
        assert body == {
            **sent, "id": str(UUID(body["id"])), "fecha_creacion": creacion.isoformat(),
            "estado": "abierto", "nivel_soporte": 1, "asignacion": None,
        }
        creados[body["id"]] = body
        assert snapshot(stack) == creados
        # Oráculo independiente del evaluador productivo, desde la creación
        # que acabamos de contrastar con todas las columnas persistidas.
        detalles[body["id"]] = {
            **body,
            "sla": {
                "primera_respuesta": {
                    "vencimiento": (creacion + respuesta).isoformat(),
                    "situacion": "pendiente_en_plazo",
                },
                "resolucion": {
                    "vencimiento": (creacion + resolucion).isoformat(),
                    "situacion": "pendiente_en_plazo",
                },
            },
        }

    ordenados = sorted(creados.values(), key=lambda row: (
        -datetime.fromisoformat(row["fecha_creacion"]).timestamp(), row["id"],
    ))
    for record in stack.settings.records:
        for ticket_id, esperado in detalles.items():
            response = stack.request("GET", f"/tickets/{ticket_id}", headers=headers(record))
            assert response.status_code == 200, response.text
            assert response.json() == esperado
        for page in (1, 2, 3):
            response = stack.request("GET", "/tickets", headers=headers(record),
                                     params={"page": page, "page_size": 2})
            assert response.status_code == 200, response.text
            body = response.json()
            assert type(body["total"]) is int
            # Igualdad completa: solo situaciones por rama, sin vencimientos
            # siquiera nulos, conservando sobre, orden, total y página vacía.
            assert body == {
                "items": [{**row, "sla": RESUMEN}
                          for row in ordenados[(page - 1) * 2:page * 2]],
                "total": 4,
            }
    assert snapshot(stack) == creados
