"""T06: listado con situaciones SLA y selección/paginación de MDA-1 intactas."""

from datetime import datetime
from uuid import UUID

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from app.schemas import TicketDetail, TicketList
from app.sla import HitosSLA
from t03_support import ticket_input
from t04_support import ROLES, configure, identity_record
from t06_support import headers, payload


def resumen(respuesta, resolucion):
    return {"primera_respuesta": {"situacion": respuesta},
            "resolucion": {"situacion": resolucion}}


@pytest.mark.parametrize("role", ROLES)
def test_r8_listado_ajeno_conserva_campos_y_solo_agrega_situaciones(sla_api, monkeypatch, role):
    api = sla_api.datos
    situaciones = [
        ("vencido_sin_completar", "vencido_sin_completar"),
        ("vencido_sin_completar", "pendiente_en_plazo"),
        ("pendiente_en_plazo", "pendiente_en_plazo"),
        ("pendiente_en_plazo", "pendiente_en_plazo"),
    ]
    esperados = {}
    with sla_api.client() as creator:
        for prioridad, estados in zip(("crítica", "alta", "media", "baja"), situaciones):
            response = creator.post(
                "/tickets", json=payload(prioridad=prioridad, cliente="demo-mda4-t06"),
                headers=headers(api.records["ingeniería"]),
            )
            assert response.status_code == 201
            ticket = response.json()
            esperados[ticket["id"]] = {**ticket, "sla": resumen(*estados)}
    before = api.snapshot()
    assert {key: before[key] for key in esperados} == {
        key: {name: value[name] for name in TicketDetail.model_fields}
        for key, value in esperados.items()
    }
    reader = identity_record("lector-ajeno-demo-t06-mda4", role)
    configure(monkeypatch, [*api.records.values(), reader])
    sla_api.referencia.now = datetime.fromisoformat("2026-12-04T12:01:00-03:00")
    with sla_api.client() as client:
        response = client.get("/tickets", params={"cliente": "demo-mda4-t06"},
                              headers=headers(reader))
    assert response.status_code == 200
    assert response.json() == {"items": [esperados[key] for key in sorted(esperados)], "total": 4}
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r8_filtros_unicode_orden_y_navegacion_sin_duplicados(sla_api, monkeypatch, role):
    import app.tickets as tickets

    api = sla_api.datos
    # Siete coincidencias; cada distractor incumple una única condición.
    filas = [dict(instant=f"2026-12-04T10:0{(n - 1) // 3}:00-03:00")
             for n in range(1, 8)]
    filas += [
        {"cliente": "otro cliente"}, {"categoria": "otra categoría"},
        {"prioridad": "baja"}, {"instant": "2026-12-04T09:59:00-03:00"},
        {"instant": "2026-12-04T10:03:00-03:00"},
        {"titulo": "otro título", "descripcion": "otra descripción"},
    ]
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
        for numero in range(len(filas), 0, -1):
            cambios = dict(filas[numero - 1])
            instant = datetime.fromisoformat(cambios.pop("instant", "2026-12-04T10:01:00-03:00"))
            datos = dict(cliente="pre-Ñ-100%-post", categoria="Straße_RED\\",
                         prioridad="crítica", titulo="Σ sintético" if numero % 3 else "otro título",
                         descripcion="ς sintética" if numero % 3 != 1 else "otra descripción")
            datos.update(cambios)
            ticket = Ticket.from_create(ticket_input(**datos), clock=lambda: instant)
            ticket.id = UUID(int=numero)
            writer.add(ticket)
    before = api.snapshot()
    orden = [str(UUID(int=n)) for n in (7, 4, 5, 6, 1, 2, 3)]
    esperados = [
        {**before[key], "sla": resumen(
            "vencido_sin_completar",
            "vencido_sin_completar" if key in orden[4:] else "pendiente_en_plazo",
        )} for key in orden
    ]
    leidos = []

    def hitos_ausentes(ticket):
        leidos.append(str(ticket.id))
        return HitosSLA(None, None)

    monkeypatch.setattr(tickets, "leer_hitos_sla", hitos_ausentes)
    sla_api.referencia.now = datetime.fromisoformat("2026-12-04T12:01:59-03:00")
    params = dict(cliente="ñ-100%", categoria="STRASSE_RED\\", prioridad="crítica",
                  desde="2026-12-04T13:00:59Z", hasta="2026-12-04T10:02:45-03:00", q="σ")
    observados = []
    with sla_api.client() as client:
        for page in (1, 2, 3, 4, 10**30):
            leidos.clear()
            response = client.get("/tickets", params=dict(params, page=page, page_size=3),
                                  headers=headers(api.records[role]))
            assert response.status_code == 200
            esperada = esperados[(page - 1) * 3:page * 3]
            assert response.json() == {"items": esperada, "total": 7}
            ids = [item["id"] for item in response.json()["items"]]
            assert leidos == ids, "Solo enriquecer la página ya seleccionada"
            observados.extend(ids)
        repeated = client.get("/tickets", params=dict(params, page=2, page_size=3),
                              headers=headers(api.records[role]))
        assert repeated.status_code == 200
        assert repeated.json() == {"items": esperados[3:6], "total": 7}
        empty = client.get("/tickets", params=dict(params, q="sin coincidencias"),
                           headers=headers(api.records[role]))
        assert empty.status_code == 200
        assert empty.json() == {"items": [], "total": 0}
    assert observados == orden
    assert len(set(observados)) == 7
    assert api.snapshot() == before


@pytest.mark.parametrize("referencia,situaciones", [
    ("10:15:59.999999", ("pendiente_en_plazo", "pendiente_en_plazo")),
    ("10:16:00", ("vencido_sin_completar", "pendiente_en_plazo")),
    ("12:00:59.999999", ("vencido_sin_completar", "pendiente_en_plazo")),
    ("12:01:00", ("vencido_sin_completar", "vencido_sin_completar")),
])
def test_r8_r10_listado_usa_referencia_para_ambos_plazos(sla_api, referencia, situaciones):
    api = sla_api.datos
    with sla_api.client() as client:
        response = client.post("/tickets", json=payload(prioridad="crítica", cliente="P1-demo-T06"),
                               headers=headers(api.records["ingeniería"]))
        assert response.status_code == 201
        ticket = response.json()
        sla_api.referencia.now = datetime.fromisoformat(f"2026-12-04T{referencia}-03:00")
        listed = client.get("/tickets", params={"cliente": "P1-demo-T06"},
                            headers=headers(api.records["operaciones"]))
    assert listed.status_code == 200
    assert listed.json() == {"items": [{**ticket, "sla": resumen(*situaciones)}], "total": 1}


def test_r8_listado_presenta_hitos_validos_sinteticos(sla_api, monkeypatch):
    import app.tickets as tickets

    api = sla_api.datos
    escenarios = [
        ("10:15:59", None, ("completado_a_tiempo", "vencido_sin_completar")),
        ("10:16:00", "11:00:00", ("completado_fuera_de_plazo", "completado_a_tiempo")),
        ("10:05:00", "12:01:00", ("completado_a_tiempo", "completado_fuera_de_plazo")),
        (None, "10:10:00", ("completado_a_tiempo", "completado_a_tiempo")),
        ("10:20:00", "10:10:00", ("completado_a_tiempo", "completado_a_tiempo")),
    ]
    esperados, hitos = {}, {}
    with sla_api.client() as client:
        for respuesta, cierre, situaciones in escenarios:
            response = client.post("/tickets", json=payload(prioridad="crítica", cliente="hitos-demo-t06"),
                                   headers=headers(api.records["ingeniería"]))
            assert response.status_code == 201
            ticket = response.json()
            esperados[ticket["id"]] = {**ticket, "sla": resumen(*situaciones)}
            hitos[ticket["id"]] = HitosSLA(*(
                datetime.fromisoformat(f"2026-12-04T{hora}-03:00") if hora else None
                for hora in (respuesta, cierre)
            ))
        monkeypatch.setattr(tickets, "leer_hitos_sla", lambda row: hitos[str(row.id)])
        sla_api.referencia.now = datetime.fromisoformat("2026-12-04T12:02:01-03:00")
        response = client.get("/tickets", params={"cliente": "hitos-demo-t06"},
                              headers=headers(api.records["operaciones"]))
    assert response.status_code == 200
    assert response.json() == {"items": [esperados[key] for key in sorted(esperados)], "total": 5}


@pytest.mark.parametrize("role", ROLES)
def test_r8_coleccion_vacia_conserva_sobre_exacto(sla_api, role):
    api = sla_api.datos
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
    with sla_api.client() as client:
        response = client.get("/tickets", headers=headers(api.records[role]))
    assert response.status_code == 200
    assert response.json() == {"items": [], "total": 0}


def test_r8_openapi_listado_sin_vencimientos_y_modelos_base_intactos(sla_api):
    assert TicketList.model_fields["items"].annotation == list[TicketDetail]
    with sla_api.client() as client:
        response = client.get("/openapi.json")
    assert response.status_code == 200
    document = response.json()
    schemas = document["components"]["schemas"]

    def resolved(schema):
        return schemas[schema["$ref"].rsplit("/", 1)[1]] if "$ref" in schema else schema

    output = document["paths"]["/tickets"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]
    listing = resolved(output)
    assert set(listing["properties"]) == set(listing["required"]) == {"items", "total"}
    item = resolved(listing["properties"]["items"]["items"])
    assert set(item["properties"]) == set(item["required"]) == set(TicketDetail.model_fields) | {"sla"}
    for name in TicketDetail.model_fields:
        assert item["properties"][name] == schemas["TicketDetail"]["properties"][name]
    sla = resolved(item["properties"]["sla"])
    assert set(sla["properties"]) == set(sla["required"]) == {"primera_respuesta", "resolucion"}
    for branch in sla["properties"].values():
        plazo = resolved(branch)
        assert set(plazo["properties"]) == set(plazo["required"]) == {"situacion"}
        situacion = resolved(plazo["properties"]["situacion"])
        assert situacion["type"] == "string"
        assert set(situacion["enum"]) == {
            "pendiente_en_plazo", "vencido_sin_completar",
            "completado_a_tiempo", "completado_fuera_de_plazo",
        }
