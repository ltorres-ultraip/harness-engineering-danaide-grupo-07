"""T15: HTTP real, logs de servidor/bases y credenciales por entorno tras recrear."""

from datetime import datetime, timedelta, timezone
import json
from urllib.parse import quote, quote_plus
from uuid import uuid4

import pytest

from t06_support import assert_detail_fields
from t15_support import headers, payload


pytestmark = pytest.mark.compose


def test_t15_image_and_databases_have_the_agreed_runtime_and_isolation(compose_stack):
    stack = compose_stack
    runtime = json.loads(stack.python(
        "import json, sys, unicodedata, psycopg, uvicorn; "
        "print(json.dumps([list(sys.version_info[:2]), unicodedata.unidata_version]))"
    ))
    assert runtime == [[3, 14], "16.0.0"]
    for service in ("db", "db-test"):
        version, encoding, unicode = stack.sql(
            "SELECT current_setting('server_version_num'), "
            "current_setting('server_encoding'), unicode_version()", service=service).split("|")
        assert 180000 <= int(version) < 190000
        assert (encoding, unicode) == ("UTF8", "16.0")
    assert stack.sql("SELECT version_num FROM alembic_version") == "0001_create_tickets"
    assert stack.sql("SELECT count(*) FROM information_schema.tables WHERE table_name = 'tickets'",
                     service="db-test") == "0"
    stack.run("run", "--rm", "--no-deps", "api", "python", "-m", "alembic", "upgrade", "head")
    stack.run("run", "--rm", "--no-deps", "api", "python", "-m", "alembic", "check")


def test_r11_r27_r28_r29_restart_revocation_and_replacement_from_external_environment(compose_stack):
    stack = compose_stack
    records, expired = stack.settings.records, stack.settings.expired
    sent = payload()
    created = stack.request("POST", "/tickets", json=sent, headers=headers(records[0]))
    assert created.status_code == 201
    ticket = created.json()
    assert stack.request("GET", "/tickets", headers=headers(expired)).status_code == 401
    # Cambiar TTL no puede recalcular la vigencia de los registros ya emitidos.
    stack.recreate(AUTH_TOKEN_TTL_HOURS="48")
    assert stack.request("GET", "/tickets", headers=headers(expired)).status_code == 401
    assert stack.request("POST", "/tickets", json=sent, headers=headers(expired)).status_code == 401
    detail = stack.request("GET", f"/tickets/{ticket['id']}", headers=headers(records[0]))
    assert detail.status_code == 200
    assert_detail_fields(detail.json(), ticket)

    now = datetime.now(timezone.utc)
    replacement = dict(identity=records[0]["identity"], role="operaciones",
                       token=f"T15_replacement_{uuid4().hex}", issued_at=now.isoformat(),
                       expires_at=(now + timedelta(hours=24)).isoformat())
    updated = [*records[1:], expired, replacement]
    stack.recreate(AUTH_TOKEN_TTL_HOURS="24", AUTH_IDENTITIES_JSON=json.dumps(updated))
    for path in ("/tickets", f"/tickets/{ticket['id']}"):
        assert stack.request("GET", path, headers=headers(records[0])).status_code == 401
        response = stack.request("GET", path, headers=headers(replacement))
        assert response.status_code == 200
    assert stack.request("POST", "/tickets", json=sent, headers=headers(records[0])).status_code == 401
    assert stack.request("POST", "/tickets", json=sent, headers=headers(replacement)).status_code == 403
    assert stack.sql("SELECT count(*) FROM tickets") == "1"
    # Una emisión propia ya vencida del reemplazo debe seguir vencida al recrear.
    replacement.update(issued_at=(now - timedelta(hours=25)).isoformat(),
                       expires_at=(now - timedelta(hours=1)).isoformat())
    stack.recreate(AUTH_IDENTITIES_JSON=json.dumps(updated))
    assert stack.request("GET", "/tickets", headers=headers(replacement)).status_code == 401
    assert stack.sql("SELECT count(*) FROM tickets") == "1"


@pytest.mark.parametrize("missing", ["AUTH_IDENTITIES_JSON", "DATABASE_URL"])
def test_r01_unconfigured_deployed_api_fails_closed(compose_stack, missing):
    stack = compose_stack
    stack.recreate(**{missing: ""})
    for path in ("/tickets", "/tickets/00000000-0000-0000-0000-000000000001"):
        response = stack.request("GET", path, headers=headers(stack.settings.records[2]))
        assert response.status_code == 503
        assert "items" not in response.json()
    response = stack.request("POST", "/tickets", json=payload(),
                             headers=headers(stack.settings.records[2]))
    assert response.status_code == 503
    assert stack.sql("SELECT count(*) FROM tickets") == "0"


def test_r24_deployed_http_and_postgresql_logs_omit_markers_on_success_and_errors(compose_stack):
    stack = compose_stack
    records = stack.settings.records
    markers = {name: f"T15_{name}_{uuid4().hex}" for name in ("description", "query", "invalid_token")}
    sent = payload(descripcion=markers["description"] + " " + markers["query"])
    created = stack.request("POST", "/tickets", json=sent, headers=headers(records[2]))
    assert created.status_code == 201
    ticket = created.json()
    for record in records:
        assert stack.request("GET", f"/tickets/{ticket['id']}", headers=headers(record)).status_code == 200
        for params in ({}, {"q": markers["query"]}, {"q": markers["query"], "page": 2},
                       {"q": markers["query"], "cliente": sent["cliente"], "categoria": sent["categoria"],
                        "prioridad": "media", "desde": ticket["fecha_creacion"], "hasta": ticket["fecha_creacion"]}):
            response = stack.request("GET", "/tickets", params=params, headers=headers(record))
            assert response.status_code == 200
            assert response.json()["total"] == 1
        invalid = stack.request("GET", "/tickets", params={"q": markers["query"], "page": 0},
                                headers=headers(record))
        assert invalid.status_code == 422
    for auth in ({}, {"Authorization": f"Bearer {markers['invalid_token']}"}, headers(stack.settings.expired)):
        assert stack.request("GET", "/tickets", params={"q": markers["query"]}, headers=auth).status_code == 401
        assert stack.request("POST", "/tickets", json=sent, headers=auth).status_code == 401
    assert stack.request("POST", "/tickets", json=sent, headers=headers(records[1])).status_code == 403
    assert stack.request("POST", "/tickets", json=dict(sent, titulo=""), headers=headers(records[2])).status_code == 422
    for invalid_body in (b'{"descripcion":"' + markers["description"].encode(), b'\xff'):
        assert stack.request("POST", "/tickets", content=invalid_body,
                             headers=dict(headers(records[2]), **{"Content-Type": "application/json"})).status_code == 422
    assert stack.request("GET", "/tickets/00000000-0000-0000-0000-000000000001",
                         headers=headers(records[2])).status_code == 404
    assert stack.request("GET", f"/tickets/{markers['query']}", headers=headers(records[2])).status_code == 422
    stack.sql("CREATE FUNCTION t15_fail_insert() RETURNS trigger LANGUAGE plpgsql AS $$ "
              "BEGIN RAISE EXCEPTION 'fallo sintético T15'; END $$; "
              "CREATE TRIGGER t15_fail AFTER INSERT ON tickets FOR EACH ROW EXECUTE FUNCTION t15_fail_insert()")
    try:
        assert stack.request("POST", "/tickets", json=sent, headers=headers(records[2])).status_code == 500
    finally:
        stack.sql("DROP TRIGGER t15_fail ON tickets; DROP FUNCTION t15_fail_insert()")
    assert stack.sql("SELECT count(*) FROM tickets") == "1", "El fallo debe revertir el INSERT"
    output = stack.run("logs", "--no-color", "api", "db", "db-test").stdout
    sensitive = [*markers.values(), *(record["token"] for record in records),
                 stack.settings.expired["token"], stack.settings.env["POSTGRES_PASSWORD"]]
    for value in sensitive:
        variants = {value, value.casefold(), quote(value, safe=""), quote_plus(value),
                    json.dumps(value, ensure_ascii=True)[1:-1]}
        assert all(variant not in output for variant in variants), "Marcador sintético expuesto en logs desplegados"
