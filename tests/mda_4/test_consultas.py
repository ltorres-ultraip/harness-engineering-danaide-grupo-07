"""T05: detalle protegido con SLA; hitos de atención solo sintéticos."""

from datetime import datetime

import pytest

from app.sla import HitosSLA
from t04_support import ROLES, configure, identity_record
from t06_support import headers, payload


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("prioridad,respuesta,resolucion,situacion", [
    ("crítica", "2026-12-04T10:15:00-03:00", "2026-12-04T12:00:00-03:00", "vencido_sin_completar"),
    ("alta", "2026-12-04T11:00:00-03:00", "2026-12-04T14:00:00-03:00", "pendiente_en_plazo"),
    ("media", "2026-12-04T14:00:00-03:00", "2026-12-05T10:00:00-03:00", "pendiente_en_plazo"),
    ("baja", "2026-12-04T18:00:00-03:00", "2026-12-07T10:00:00-03:00", "pendiente_en_plazo"),
])
def test_r7_detalle_de_ticket_ajeno_conserva_datos_y_agrega_sla(
    sla_api, monkeypatch, role, prioridad, respuesta, resolucion, situacion,
):
    api = sla_api.datos
    with sla_api.client() as creator:
        created = creator.post("/tickets", json=payload(prioridad=prioridad),
                               headers=headers(api.records["ingeniería"]))
    assert created.status_code == 201
    ticket = created.json()
    before = api.snapshot()
    assert before[ticket["id"]] == ticket
    # Otra instancia/sesión e identidad, también cuando coinciden los roles.
    reader = identity_record("lector-ajeno-demo-mda4", role)
    configure(monkeypatch, [*api.records.values(), reader])
    with sla_api.client() as client:
        response = client.get(f"/tickets/{ticket['id']}", headers=headers(reader))
    assert response.status_code == 200
    assert response.json() == {
        **before[ticket["id"]],
        "sla": {
            "primera_respuesta": {"vencimiento": respuesta, "situacion": situacion},
            "resolucion": {"vencimiento": resolucion, "situacion": "pendiente_en_plazo"},
        },
    }
    assert api.snapshot() == before


@pytest.mark.parametrize("respuesta,cierre,situaciones", [
    ("10:15:59", None, ("completado_a_tiempo", "vencido_sin_completar")),
    ("10:16:00", "11:00:00", ("completado_fuera_de_plazo", "completado_a_tiempo")),
    ("10:05:00", "12:01:00", ("completado_a_tiempo", "completado_fuera_de_plazo")),
    (None, "10:10:00", ("completado_a_tiempo", "completado_a_tiempo")),
    ("10:20:00", "10:10:00", ("completado_a_tiempo", "completado_a_tiempo")),
])
def test_r7_detalle_presenta_hitos_validos_sinteticos(
    sla_api, monkeypatch, respuesta, cierre, situaciones,
):
    import app.tickets as tickets

    api = sla_api.datos
    with sla_api.client() as client:
        created = client.post("/tickets", json=payload(prioridad="crítica"),
                              headers=headers(api.records["ingeniería"]))
    assert created.status_code == 201
    ticket = created.json()
    hitos = HitosSLA(*(
        datetime.fromisoformat(f"2026-12-04T{hora}-03:00") if hora else None
        for hora in (respuesta, cierre)
    ))
    leidos = []

    def fuente_sintetica(row):
        leidos.append(str(row.id))
        return hitos

    # Fuente interna prevista por D4; no sustituye permisos, sesión ni consulta.
    monkeypatch.setattr(tickets, "leer_hitos_sla", fuente_sintetica, raising=False)
    sla_api.referencia.now = datetime.fromisoformat("2026-12-04T12:02:01-03:00")
    with sla_api.client() as client:
        response = client.get(f"/tickets/{ticket['id']}",
                              headers=headers(api.records["operaciones"]))
    assert response.status_code == 200
    assert response.json() == {
        **ticket,
        "sla": {
            "primera_respuesta": {
                "vencimiento": "2026-12-04T10:15:00-03:00", "situacion": situaciones[0],
            },
            "resolucion": {
                "vencimiento": "2026-12-04T12:00:00-03:00", "situacion": situaciones[1],
            },
        },
    }
    assert leidos == [ticket["id"]]


@pytest.mark.parametrize("referencia,situaciones", [
    ("10:15:59.999999", ("pendiente_en_plazo", "pendiente_en_plazo")),
    ("10:16:00", ("vencido_sin_completar", "pendiente_en_plazo")),
    ("12:00:59.999999", ("vencido_sin_completar", "pendiente_en_plazo")),
    ("12:01:00", ("vencido_sin_completar", "vencido_sin_completar")),
])
def test_r7_r10_detalle_usa_referencia_de_recepcion_para_ambos_plazos(
    sla_api, referencia, situaciones,
):
    api = sla_api.datos
    with sla_api.client() as client:
        created = client.post("/tickets", json=payload(prioridad="crítica"),
                              headers=headers(api.records["soporte y producto"]))
        assert created.status_code == 201
        sla_api.referencia.now = datetime.fromisoformat(f"2026-12-04T{referencia}-03:00")
        response = client.get(f"/tickets/{created.json()['id']}",
                              headers=headers(api.records["operaciones"]))
    assert response.status_code == 200
    body = response.json()
    assert "sla" in body, "Falta el detalle SLA en GET"
    assert (body["sla"]["primera_respuesta"]["situacion"],
            body["sla"]["resolucion"]["situacion"]) == situaciones
