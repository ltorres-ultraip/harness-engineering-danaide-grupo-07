"""R24: éxitos HTTP, parámetros y filas de persistencia sin contenido sensible."""

import pytest
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models import Ticket
from t04_support import ROLES
from t06_support import assert_detail_fields, assert_list_fields, creation_api, headers
from t14_support import LEVELS, assert_private_logs, invoke, log_api, service_logs


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("operation", ["detail", "list", "search", "combined"])
def test_r24_successful_reads_do_not_log_descriptions_credentials_or_search(
    log_api, caplog, operation, role, level,
):
    api = log_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog, level) as records:
        response = invoke(api, client, operation, auth_headers=headers(api.records[role]))
    assert response.status_code == 200, response.text
    if operation == "detail":
        assert_detail_fields(response.json(), api.ticket)
    else:
        assert_list_fields(response.json(), [api.ticket])
    assert statements, "La operación debe consultar persistencia real"
    assert api.snapshot() == before
    assert_private_logs(api, records)


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("role", ["soporte y producto", "ingeniería"])
def test_r24_creation_keeps_description_and_token_out_of_sql_and_application_logs(
    log_api, caplog, role, level,
):
    api = log_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog, level) as records:
        response = invoke(api, client, "create", auth_headers=headers(api.records[role]))
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["descripcion"] == api.ticket["descripcion"]
    assert api.snapshot() == {**before, body["id"]: body}
    assert any(sql.lstrip().upper().startswith("INSERT INTO TICKETS") for sql in statements)
    assert_private_logs(api, records)


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("case", ["no-match", "past-last", "empty-collection"])
def test_r22_r25_r24_empty_results_and_out_of_range_page_keep_query_values_private(
    log_api, caplog, case, level,
):
    api = log_api
    params = {"q": api.markers["query"]}
    total = 0
    if case == "no-match":
        # Un token puede llegar como texto de búsqueda; tampoco debe aparecer
        # en los parámetros SQL registrados, aunque no haya coincidencias.
        params["q"] = api.records["ingeniería"]["token"]
    elif case == "past-last":
        params.update(page=2, page_size=1)
        total = 1
    else:
        with Session(api.engine) as writer, writer.begin():
            writer.execute(delete(Ticket))
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog, level) as records:
        response = client.get("/tickets", params=params, headers=headers(api.records["ingeniería"]))
    assert response.status_code == 200, response.text
    assert response.json() == {"items": [], "total": total}
    assert statements
    assert api.snapshot() == before
    assert_private_logs(api, records)
