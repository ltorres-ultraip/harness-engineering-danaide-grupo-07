"""T05: contrato de detalle separado de la creación y modelos base intactos."""

from datetime import datetime
from uuid import UUID

import pytest

from app.schemas import TicketCreate, TicketDetail, TicketList
from t06_support import assert_created, assert_error, headers, payload


CAMPOS = {
    "cliente", "categoria", "prioridad", "titulo", "descripcion", "id",
    "fecha_creacion", "estado", "nivel_soporte", "asignacion",
}
SITUACIONES = {
    "pendiente_en_plazo", "vencido_sin_completar",
    "completado_a_tiempo", "completado_fuera_de_plazo",
}


@pytest.mark.parametrize("role", ["soporte y producto", "ingeniería"])
@pytest.mark.parametrize("prioridad", ["crítica", "alta", "media", "baja"])
def test_r13_post_conserva_status_campos_tipos_y_persistencia(sla_api, role, prioridad):
    api = sla_api.datos
    sent = payload(prioridad=prioridad, titulo=" Título sintético ñ 💧 ")
    before = api.snapshot()
    with sla_api.client() as client:
        response = client.post("/tickets", json=sent, headers=headers(api.records[role]))
    body = assert_created(api, response, sent, before)
    assert set(body) == CAMPOS
    assert all(type(body[name]) is str for name in CAMPOS - {"nivel_soporte", "asignacion"})
    assert type(body["nivel_soporte"]) is int
    assert body["asignacion"] is None
    assert UUID(body["id"]).version == 4
    assert datetime.fromisoformat(body["fecha_creacion"]).isoformat() == "2026-12-04T10:00:00-03:00"


@pytest.mark.parametrize("extra", [
    {"sla": {"primera_respuesta": {"situacion": "completado_a_tiempo"}}},
    {"primera_respuesta": "2026-12-04T10:00:00-03:00"},
    {"resolucion": "2026-12-04T10:00:00-03:00"},
    {"situacion": "completado_a_tiempo"},
    {"vencimiento": "2026-12-04T12:00:00-03:00"},
])
def test_r13_post_rechaza_campos_sla_sin_escribir(sla_api, extra):
    api = sla_api.datos
    before = api.snapshot()
    with sla_api.client() as client, api.capture_sql() as statements:
        response = client.post("/tickets", json=payload(**extra),
                               headers=headers(api.records["ingeniería"]))
    errors = assert_error(response, 422, field=next(iter(extra)))
    assert {error.code for error in errors} == {"extra_forbidden"}
    assert statements == []
    assert api.snapshot() == before


@pytest.mark.parametrize("changes,field", [({"prioridad": "urgente"}, "prioridad"),
                                          ({"titulo": " "}, "titulo")])
def test_r13_post_conserva_validacion_vigente(sla_api, changes, field):
    api = sla_api.datos
    before = api.snapshot()
    with sla_api.client() as client, api.capture_sql() as statements:
        response = client.post("/tickets", json=payload(**changes),
                               headers=headers(api.records["ingeniería"]))
    assert_error(response, 422, field=field)
    assert statements == []
    assert api.snapshot() == before


def test_r7_r13_openapi_separa_detalle_sla_y_creacion(sla_api):
    assert set(TicketDetail.model_fields) == CAMPOS
    assert set(TicketCreate.model_fields) == {"cliente", "categoria", "prioridad", "titulo", "descripcion"}
    assert set(TicketList.model_fields) == {"items", "total"}
    assert TicketList.model_fields["items"].annotation == list[TicketDetail]
    with sla_api.client() as client:
        response = client.get("/openapi.json")
    assert response.status_code == 200
    document = response.json()
    schemas = document["components"]["schemas"]

    def resolved(schema):
        return schemas[schema["$ref"].rsplit("/", 1)[1]] if "$ref" in schema else schema

    def output(path, method, status):
        return resolved(document["paths"][path][method]["responses"][status]["content"]["application/json"]["schema"])

    post = output("/tickets", "post", "201")
    detail = output("/tickets/{id}", "get", "200")
    assert set(post["properties"]) == CAMPOS
    assert set(post["required"]) == CAMPOS
    assert set(detail["properties"]) == CAMPOS | {"sla"}
    assert set(detail["required"]) == CAMPOS | {"sla"}
    for name in CAMPOS:
        assert detail["properties"][name] == post["properties"][name]
    sla = resolved(detail["properties"]["sla"])
    assert set(sla["properties"]) == set(sla["required"]) == {"primera_respuesta", "resolucion"}
    for branch in sla["properties"].values():
        plazo = resolved(branch)
        assert set(plazo["properties"]) == set(plazo["required"]) == {"vencimiento", "situacion"}
        assert plazo["properties"]["vencimiento"]["type"] == "string"
        assert plazo["properties"]["vencimiento"]["format"] == "date-time"
        situacion = resolved(plazo["properties"]["situacion"])
        assert situacion["type"] == "string"
        assert set(situacion["enum"]) == SITUACIONES
    request = resolved(document["paths"]["/tickets"]["post"]["requestBody"]["content"]["application/json"]["schema"])
    assert set(request["properties"]) == set(TicketCreate.model_fields)
    assert request["additionalProperties"] is False
