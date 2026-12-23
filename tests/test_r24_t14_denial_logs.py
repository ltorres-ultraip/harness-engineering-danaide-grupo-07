"""R24/R1/R2: rechazos de acceso sin SQL ni contenido sensible en logs."""

import pytest

from t04_support import EXPIRES_AT, configure
from t06_support import assert_error, creation_api, headers
from t14_support import assert_private_logs, invoke, log_api, service_logs


@pytest.mark.parametrize("credential", ["absent", "invalid", "expired", "revoked"])
@pytest.mark.parametrize("operation", ["create", "detail", "list", "search"])
@pytest.mark.parametrize("invalid_input", [False, True])
def test_r01_r24_rejected_credentials_never_log_ticket_body_query_or_token(
    log_api, monkeypatch, caplog, credential, operation, invalid_input,
):
    api = log_api
    record = api.records["ingeniería"]
    auth_headers = headers(record)
    if credential == "absent":
        auth_headers = {}
    elif credential == "invalid":
        auth_headers = {"Authorization": "Bearer " + api.markers["invalid_token"]}
    elif credential == "expired":
        api.clock.now = EXPIRES_AT
    else:
        # La siguiente instancia lee la configuración sin el token revocado.
        configure(monkeypatch, [other for other in api.records.values() if other is not record])
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog) as records:
        response = invoke(api, client, operation, auth_headers=auth_headers, invalid=invalid_input)
    assert_error(response, 401)
    assert response.headers.get("WWW-Authenticate") == "Bearer"
    assert statements == []
    assert api.snapshot() == before
    assert_private_logs(api, records)


@pytest.mark.parametrize("invalid_input", [False, True])
def test_r02_r24_operations_creation_denial_does_not_log_body_or_credential(
    log_api, caplog, invalid_input,
):
    api = log_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog) as records:
        response = invoke(api, client, "create", auth_headers=headers(api.records["operaciones"]),
                          invalid=invalid_input)
    assert_error(response, 403)
    assert statements == []
    assert api.snapshot() == before
    assert_private_logs(api, records)
