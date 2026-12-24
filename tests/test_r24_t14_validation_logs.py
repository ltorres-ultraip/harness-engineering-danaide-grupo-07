"""R24/R8–R10/R23: sanitización en errores de cuerpo, identificador y consulta."""

import pytest

from t06_support import assert_error, creation_api, headers
from t14_support import assert_private_logs, log_api, sensitive_payload, service_logs


@pytest.mark.parametrize("case,field", [
    ("missing", "cliente"), ("blank", "titulo"), ("null", "descripcion"),
    ("wrong-type", "descripcion"), ("priority", "prioridad"), ("extra", "campo_extra"),
    ("malformed-json", None), ("invalid-utf8", None),
    ("cliente-limit", "cliente"), ("categoria-limit", "categoria"),
    ("titulo-limit", "titulo"), ("descripcion-limit", "descripcion"),
])
def test_r08_r09_r10_r24_invalid_body_never_appears_in_validation_logs(
    log_api, caplog, case, field,
):
    api = log_api
    sent = sensitive_payload(api)
    if case == "missing":
        del sent["cliente"]
    elif case == "blank":
        sent["titulo"] = "\u2003"
    elif case == "null":
        sent["descripcion"] = None
    elif case == "wrong-type":
        sent["descripcion"] = {"sintetico": api.markers["description"]}
    elif case == "priority":
        sent["prioridad"] = api.markers["description"]
    elif case == "extra":
        sent["campo_extra"] = api.markers["description"]
    elif case.endswith("-limit"):
        maximum = {"cliente": 255, "categoria": 255, "titulo": 200, "descripcion": 32_767}[field]
        marker = api.markers["description"]
        sent[field] = marker + "x" * (maximum + 1 - len(marker))
    kwargs = {"json": sent}
    if case in ("malformed-json", "invalid-utf8"):
        raw = ('{"descripcion":"' + api.markers["description"]).encode()
        kwargs = {"content": raw + (b'\xff"}' if case == "invalid-utf8" else b'"')}
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog) as records:
        response = client.post("/tickets", **kwargs, headers={
            **headers(api.records["ingeniería"]), "Content-Type": "application/json",
        })
    assert_error(response, 422, field=field)
    assert api.markers["description"] not in response.text
    assert statements == []
    assert api.snapshot() == before
    assert_private_logs(api, records)


@pytest.mark.parametrize("case,field", [
    ("cliente", "cliente"), ("categoria", "categoria"), ("prioridad", "prioridad"),
    ("q", "q"), ("desde", "desde"), ("hasta", "hasta"), ("range", "hasta"),
    ("page", "page"), ("page_size", "page_size"), ("page_decimal", "page"),
])
def test_r23_r24_invalid_query_does_not_log_markers_or_validation_input(
    log_api, caplog, case, field,
):
    api = log_api
    marker = api.markers["query"]
    params = {"q": marker, "cliente": api.ticket["cliente"]}
    invalid = {
        "cliente": "", "categoria": "\t", "prioridad": marker, "q": " ",
        "desde": marker, "hasta": marker, "page": "0", "page_size": "101",
        "page_decimal": "1.5",
    }
    if case == "range":
        params.update(desde="2026-12-05T11:00-03:00", hasta="2026-12-04T10:30-03:00")
    else:
        params[field] = invalid[case]
        if case == "q":
            params["cliente"] = marker
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog) as records:
        response = client.get("/tickets", params=params, headers=headers(api.records["ingeniería"]))
    assert_error(response, 422, field=field)
    assert marker not in response.text
    assert statements == []
    assert api.snapshot() == before
    assert_private_logs(api, records)


def test_r23_r24_invalid_id_does_not_log_received_path(log_api, caplog):
    api = log_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements, service_logs(caplog) as records:
        response = client.get("/tickets/" + api.markers["description"],
                              headers=headers(api.records["ingeniería"]))
    assert_error(response, 422, field="id")
    assert api.markers["description"] not in response.text
    assert statements == []
    assert api.snapshot() == before
    assert_private_logs(api, records)
