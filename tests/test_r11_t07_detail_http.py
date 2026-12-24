"""T07/R4/R11: detalle persistido, roles y tickets de otro creador."""

import pytest

from app.schemas import TicketDetail
from t04_support import ROLES
from t06_support import creation_api, headers, payload


@pytest.mark.parametrize("reader_role", ROLES)
@pytest.mark.parametrize("creator_role", ["soporte y producto", "ingeniería"])
@pytest.mark.parametrize("priority", ["crítica", "alta", "media", "baja"])
def test_r04_r11_all_roles_read_complete_ticket_across_instances(
    creation_api, reader_role, creator_role, priority,
):
    api = creation_api
    sent = payload(prioridad=priority, titulo=" Otro ticket sintético ñ 💧 ",
                   descripcion="\tDetalle sintético de otro creador.\n")
    with api.client() as creator:
        created = creator.post("/tickets", json=sent,
                               headers=headers(api.records[creator_role]))
    assert created.status_code == 201, created.text
    expected = created.json()
    before = api.snapshot()
    assert before[expected["id"]] == expected

    # Otra instancia y sesión deben leer el registro confirmado por POST.
    # El ticket previo de la fixture actúa como distractor.
    with api.client() as reader, api.capture_sql() as statements:
        response = reader.get(f"/tickets/{expected['id']}",
                              headers=headers(api.records[reader_role]))

    assert response.status_code == 200, response.text
    body = response.json()
    assert set(body) == set(TicketDetail.model_fields)
    assert body == expected
    detail = TicketDetail.model_validate(body)
    assert detail.fecha_creacion.utcoffset().total_seconds() == -3 * 3600
    assert detail.fecha_creacion.second == detail.fecha_creacion.microsecond == 0
    assert statements, "El detalle debe consultar la persistencia real"
    assert not any(sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                   for sql in statements)
    assert api.snapshot() == before
