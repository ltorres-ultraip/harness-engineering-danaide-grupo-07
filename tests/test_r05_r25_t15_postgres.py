"""T15: integración real del esquema, HTTP y consultas sobre PostgreSQL."""

from datetime import datetime, timedelta
from uuid import UUID

from alembic import command
import pytest
from sqlalchemy import inspect, text

from t06_support import assert_detail_fields
from t15_support import MINUTE, assert_page, headers, payload


pytestmark = pytest.mark.postgres


def test_r05_r06_r07_r11_initial_migration_persists_and_is_repeatable(pg_database, monkeypatch):
    from t15_support import configure_api

    assert inspect(pg_database.engine).get_table_names() == []
    pg_database.migrate()
    inspector = inspect(pg_database.engine)
    assert set(inspector.get_table_names()) == {"alembic_version", "tickets"}
    columns = {column["name"]: column for column in inspector.get_columns("tickets")}
    assert set(columns) == {"id", "cliente", "categoria", "prioridad", "titulo", "descripcion",
                            "fecha_creacion", "estado", "nivel_soporte", "asignacion"}
    assert all(not column["nullable"] for name, column in columns.items() if name != "asignacion")
    assert columns["asignacion"]["nullable"]
    assert inspector.get_pk_constraint("tickets")["constrained_columns"] == ["id"]
    tickets = [pg_database.seed(index, minute=MINUTE + timedelta(seconds=47), prioridad=priority)
               for index, priority in enumerate(("crítica", "alta", "media", "baja"), 1)]
    for ticket in tickets:
        assert ticket["fecha_creacion"] == "2026-12-16T10:30:00-03:00"
        assert (ticket["estado"], ticket["nivel_soporte"], ticket["asignacion"]) == ("abierto", 1, None)
    pg_database.migrate()
    command.check(pg_database.config())
    assert pg_database.snapshot() == {ticket["id"]: ticket for ticket in tickets}
    with pg_database.engine.connect() as connection:
        assert connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == "0001_create_tickets"
        assert connection.execute(text(
            "SELECT extract(epoch from fecha_creacion) FROM tickets ORDER BY id LIMIT 1"
        )).scalar_one() == int(MINUTE.timestamp())
    api = configure_api(pg_database, monkeypatch)
    with api.client() as client:
        for ticket in tickets:
            detail = client.get(f"/tickets/{ticket['id']}", headers=headers(api.records[2]))
            assert detail.status_code == 200
            assert_detail_fields(detail.json(), ticket)


@pytest.mark.parametrize("role_index", [0, 2])
@pytest.mark.parametrize("priority", ["crítica", "alta", "media", "baja"])
def test_r05_r06_r07_r11_http_creation_survives_new_sessions_and_lifespan(pg_api, role_index, priority):
    api = pg_api
    sent = payload(prioridad=priority, cliente="ñ" * 255, categoria="💧" * 255,
                   titulo="Ñ" * 200, descripcion="💧" * 32767)
    before = datetime.now().astimezone()
    with api.client() as client:
        response = client.post("/tickets", json=sent, headers=headers(api.records[role_index]))
    after = datetime.now().astimezone()
    assert response.status_code == 201
    ticket = response.json()
    assert {key: ticket[key] for key in sent} == sent
    assert UUID(ticket["id"]).version == 4
    created = datetime.fromisoformat(ticket["fecha_creacion"])
    assert created.utcoffset() == timedelta(hours=-3)
    assert created.second == created.microsecond == 0
    assert before.replace(second=0, microsecond=0) <= created <= after
    assert (ticket["estado"], ticket["nivel_soporte"], ticket["asignacion"]) == ("abierto", 1, None)
    assert api.database.snapshot() == {ticket["id"]: ticket}
    with api.client() as restarted:
        detail = restarted.get(f"/tickets/{ticket['id']}", headers=headers(api.records[1]))
        assert detail.status_code == 200
        assert_detail_fields(detail.json(), ticket)


@pytest.fixture
def combined_pg_api(pg_api):
    api = pg_api
    matches = []
    for number in range(1, 126):
        values = payload(cliente="pre-cliente-ñ-100%-post", categoria="Straße_RED\\",
                         titulo="Σ sintético" if number % 3 != 0 else "Otro título",
                         descripcion="ς sintética" if number % 3 != 1 else "Otra descripción")
        minute = MINUTE + timedelta(minutes=(number - 1) // 15 if number <= 45 else 1)
        if number > 45:
            mismatch = number % 6
            if mismatch == 0:
                values["cliente"] = "otro cliente"
            elif mismatch == 1:
                values["categoria"] = "otra categoría"
            elif mismatch == 2:
                values["prioridad"] = "alta"
            elif mismatch == 3:
                minute = MINUTE - timedelta(minutes=1)
            elif mismatch == 4:
                minute = MINUTE + timedelta(minutes=3)
            else:
                values.update(titulo="Otro título", descripcion="Otra descripción")
        ticket = api.database.seed(number, minute=minute, **values)
        if number <= 45:
            matches.append(ticket)
    expected = [matches[index - 1] for index in [*range(31, 46), *range(16, 31), *range(1, 16)]]
    params = dict(cliente="Ñ-100%", categoria="STRASSE_RED\\", prioridad="media",
                  desde="2026-12-16T13:30:59Z", hasta="2026-12-16T10:32:45-03:00", q="σ")
    return api, expected, params


@pytest.mark.parametrize("role_index", [0, 1, 2])
def test_r13_r17_r18_r19_r21_r25_combined_filtered_navigation(combined_pg_api, role_index):
    api, expected, params = combined_pg_api
    before = api.database.snapshot()
    seen = []
    with api.client() as client:
        for page in (1, 2, 3, 4):
            query = params if page == 1 else dict(params, page=page)
            response = client.get("/tickets", params=query, headers=headers(api.records[role_index]))
            assert_page(response, expected[(page - 1) * 20:page * 20], total=45)
            seen.extend(item["id"] for item in response.json()["items"])
        assert_page(client.get("/tickets", params=dict(params, page=10**30),
                               headers=headers(api.records[role_index])), [], total=45)
    assert seen == [item["id"] for item in expected]
    assert len(set(seen)) == 45
    assert api.database.snapshot() == before


@pytest.mark.parametrize("size", [1, 17, 100])
def test_r20_r21_filtered_page_sizes(combined_pg_api, size):
    api, expected, params = combined_pg_api
    with api.client() as client:
        assert_page(client.get("/tickets", params=dict(params, page_size=size),
                               headers=headers(api.records[1])), expected[:size], total=45)


@pytest.mark.parametrize("params,indices", [
    ({"desde": "2026-12-16T13:30:59Z"}, [2, 3]),
    ({"hasta": "2026-12-16T10:30:01-03:00"}, [1, 2]),
    ({"desde": "2026-12-16T13:30:59Z", "hasta": "2026-12-16T13:30:01Z"}, [2]),
    ({}, [1, 2, 3]),
])
def test_r15_r18_independent_inclusive_date_bounds(pg_api, params, indices):
    api = pg_api
    tickets = {n: api.database.seed(n, minute=MINUTE + timedelta(minutes=n - 2)) for n in (1, 2, 3)}
    with api.client() as client:
        assert_page(client.get("/tickets", params=params, headers=headers(api.records[1])),
                    [tickets[n] for n in reversed(indices)])


def test_r22_empty_collection_and_nonmatching_query(pg_api):
    api = pg_api
    with api.client() as client:
        assert_page(client.get("/tickets", headers=headers(api.records[0])), [])
        api.database.seed(1)
        assert_page(client.get("/tickets", params={"q": "sin-coincidencia-t15"},
                               headers=headers(api.records[0])), [])


@pytest.mark.parametrize("params,field", [
    ({"cliente": " "}, "cliente"), ({"categoria": ""}, "categoria"),
    ({"prioridad": "urgente"}, "prioridad"), ({"q": "\t"}, "q"),
    ({"desde": "2026-12-16T10:30:00"}, "desde"), ({"hasta": "inválido"}, "hasta"),
    ({"desde": "2026-12-17T10:30:00-03:00", "hasta": "2026-12-16T10:30:00-03:00"}, "hasta"),
    ({"page": "1.5"}, "page"), ({"page": 0}, "page"),
    ({"page_size": 0}, "page_size"), ({"page_size": 101}, "page_size"),
])
def test_r23_invalid_parameters_preserve_database(pg_api, params, field):
    api = pg_api
    api.database.seed(1)
    before = api.database.snapshot()
    with api.client() as client:
        response = client.get("/tickets", params=params, headers=headers(api.records[1]))
    assert response.status_code == 422
    assert field in [error["field"] for error in response.json()["detail"]]
    assert api.database.snapshot() == before
