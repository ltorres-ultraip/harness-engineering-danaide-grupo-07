"""T08/R4/R13/R21/R22: listado protegido base, sin paginación todavía."""

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from app.schemas import TicketList
from t04_support import ROLES
from t06_support import assert_list_fields, creation_api, headers, payload


@pytest.mark.parametrize("reader_role", ROLES)
@pytest.mark.parametrize("creator_role", ["soporte y producto", "ingeniería"])
def test_r04_r13_r21_all_roles_list_persisted_tickets_from_other_creators(
    creation_api, reader_role, creator_role,
):
    api = creation_api
    with api.client() as creator:
        created = creator.post(
            "/tickets", headers=headers(api.records[creator_role]),
            json=payload(titulo="Ticket ajeno sintético T08",
                         descripcion="\tDetalle sintético de listado ñ 💧\n"),
        )
    assert created.status_code == 201, created.text
    before = api.snapshot()
    assert len(before) == 2

    # Otra instancia debe listar tanto el ticket previo como el recién creado.
    with api.client() as reader, api.capture_sql() as statements:
        response = reader.get("/tickets", headers=headers(api.records[reader_role]))

    assert response.status_code == 200, response.text
    body = response.json()
    assert set(body) == set(TicketList.model_fields)
    listing = TicketList.model_validate(body)
    assert listing.total == len(before)
    assert len(listing.items) == len(before)
    assert {item["id"] for item in body["items"]} == set(before)
    assert_list_fields(body, [before[item["id"]] for item in body["items"]])
    assert statements, "El listado debe consultar la persistencia real"
    assert not any(sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                   for sql in statements)
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r04_r22_empty_collection_returns_success_with_empty_items_and_zero_total(
    creation_api, role,
):
    api = creation_api
    # Vaciar exclusivamente la base SQLite sintética nueva de esta prueba.
    with Session(api.engine) as writer, writer.begin():
        writer.execute(delete(Ticket))
    assert api.snapshot() == {}

    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", headers=headers(api.records[role]))

    assert response.status_code == 200, response.text
    assert response.json() == {"items": [], "total": 0}
    assert statements, "Una colección vacía también se consulta en persistencia"
    assert api.snapshot() == {}
