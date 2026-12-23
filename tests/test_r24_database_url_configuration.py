"""Una URL con puerto inválido conserva OpenAPI y falla con 503 sin exponerla."""

import pytest

from t06_support import assert_error, creation_api, headers, payload
from t14_support import LEVELS, service_logs


@pytest.mark.parametrize("port", ["no-numerico", "54x2", ""])
@pytest.mark.parametrize("level", LEVELS)
def test_r24_invalid_database_port_serves_openapi_and_configuration_errors(
    creation_api, monkeypatch, caplog, port, level,
):
    api = creation_api
    before = api.snapshot()
    ticket_id = next(iter(before))
    password = "clave-sintetica-puerto-invalido"
    database_url = f"postgresql+psycopg://demo:{password}@localhost:{port}/demo"
    monkeypatch.setenv("DATABASE_URL", database_url)

    with service_logs(caplog, level) as records, api.capture_sql() as statements, api.client() as client:
        assert client.get("/openapi.json").status_code == 200
        assert client.app.state.engine is None
        auth = headers(api.records["ingeniería"])
        responses = [
            client.post("/tickets", json=payload(), headers=auth),
            client.get(f"/tickets/{ticket_id}", headers=auth),
            client.get("/tickets", headers=auth),
            client.get("/tickets", params={"q": "demo"}, headers=auth),
        ]
        for response in responses:
            errors = assert_error(response, 503)
            assert errors[0].code == "configuration_error"
            assert database_url not in response.text
            assert password not in response.text

    assert statements == []
    assert api.snapshot() == before
    assert all(database_url not in record.getMessage() and password not in record.getMessage()
               and record.exc_info is None for record in records)
