"""NUL se rechaza antes de SQL, con el mismo contrato en SQLite y PostgreSQL."""

import pytest
from sqlalchemy import event
from sqlalchemy.engine import Engine

from t15_support import headers, payload


NUL_VALUES = [
    pytest.param("\x00", id="only-nul"),
    pytest.param("\x00marcador-sintetico", id="leading-nul"),
    pytest.param("marcador\x00sintetico", id="embedded-nul"),
    pytest.param("marcador-sintetico\x00", id="trailing-nul"),
]


@pytest.fixture
def captured_sql():
    statements = []

    def capture(connection, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    event.listen(Engine, "before_cursor_execute", capture)
    try:
        yield statements
    finally:
        event.remove(Engine, "before_cursor_execute", capture)


def assert_invalid_nul(response, field):
    assert response.status_code == 422, response.text
    errors = response.json()["detail"]
    assert len(errors) == 1
    assert set(errors[0]) == {"code", "message", "field"}
    assert errors[0]["field"] == field
    assert errors[0]["code"]
    assert errors[0]["message"]
    assert "marcador" not in response.text
    assert "\x00" not in response.text
    assert "\\u0000" not in response.text


@pytest.mark.parametrize("field", ["cliente", "categoria", "prioridad", "titulo", "descripcion"])
@pytest.mark.parametrize("value", NUL_VALUES)
def test_r08_creation_with_nul_is_rejected_without_sql_or_changes(
    unicode_api, captured_sql, field, value,
):
    api = unicode_api
    api.database.seed(1)
    before = api.database.snapshot()
    with api.client() as client:
        captured_sql.clear()
        response = client.post("/tickets", json=payload(**{field: value}),
                               headers=headers(api.records[2]))
        assert_invalid_nul(response, field)
        assert captured_sql == []
    assert api.database.snapshot() == before


@pytest.mark.parametrize("field", ["cliente", "categoria", "prioridad", "q"])
@pytest.mark.parametrize("value", NUL_VALUES)
def test_r23_filter_with_nul_is_rejected_without_sql_or_changes(
    unicode_api, captured_sql, field, value,
):
    api = unicode_api
    api.database.seed(1)
    before = api.database.snapshot()
    with api.client() as client:
        captured_sql.clear()
        response = client.get("/tickets", params={field: value},
                              headers=headers(api.records[1]))
        assert_invalid_nul(response, field)
        assert captured_sql == []
    assert api.database.snapshot() == before


@pytest.mark.parametrize("field", ["desde", "hasta"])
def test_r23_nul_as_date_separator_is_rejected_before_normalization_or_sql(
    unicode_api, captured_sql, field,
):
    api = unicode_api
    api.database.seed(1)
    before = api.database.snapshot()
    with api.client() as client:
        captured_sql.clear()
        response = client.get("/tickets", params={field: "2026-12-16\x0010:30:00-03:00"},
                              headers=headers(api.records[1]))
        assert_invalid_nul(response, field)
        assert captured_sql == []
    assert api.database.snapshot() == before
