"""T14: marcadores sintéticos y captura de logs durante operaciones reales."""

from contextlib import contextmanager
import json
import logging
from urllib.parse import quote, quote_plus
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.models import Ticket
from t06_support import creation_api, headers, payload


LEVELS = [pytest.param(logging.INFO, id="info"), pytest.param(logging.DEBUG, id="debug")]
SERVICE_LOGGERS = ("app", "fastapi", "starlette", "sqlalchemy", "uvicorn", "hypercorn", "gunicorn")


@pytest.fixture
def log_api(creation_api):
    api = creation_api
    api.markers = {name: f"T14_{name}_{uuid4().hex}"
                   for name in ("description", "query", "failure", "invalid_token")}
    # Sembrar fuera de la captura: este motor pertenece a la fixture, mientras
    # que el motor real de la API aplica su propia configuración de logging.
    with Session(api.engine) as writer, writer.begin():
        ticket = writer.query(Ticket).one()
        ticket.titulo = "Ticket sintético T14"
        ticket.descripcion = api.markers["description"] + " " + api.markers["query"]
    api.ticket = next(iter(api.snapshot().values()))
    return api


@contextmanager
def service_logs(caplog, level=logging.INFO):
    records = []
    # INFO/DEBUG activan observación de las bibliotecas sin cambiar echo,
    # hide_parameters, handlers ni filtros de la aplicación.
    with caplog.at_level(level), caplog.at_level(level, logger="sqlalchemy.engine"):
        caplog.clear()
        try:
            yield records
        finally:
            records.extend(record for record in caplog.records
                           if record.name == "root" or any(
                               record.name == name or record.name.startswith(name + ".")
                               for name in SERVICE_LOGGERS))
    # httpx/httpx2 pertenecen al cliente de TestClient: no son el access log
    # de un servidor desplegado. El servidor real se verifica en T15.


def assert_private_logs(api, records):
    formatter = logging.Formatter()
    output = "\n".join(
        formatter.format(record) + "\n" + repr(record.args)
        for record in records
    )
    markers = [*api.markers.values(), *(record["token"] for record in api.records.values())]
    for marker in markers:
        variants = {marker, marker.casefold(), quote(marker, safe=""), quote_plus(marker),
                    json.dumps(marker, ensure_ascii=True)[1:-1]}
        for value in variants:
            assert value not in output, f"Marcador sintético expuesto en logs del servicio: {value}\n{output}"


def sensitive_payload(api, **changes):
    return payload(descripcion=api.ticket["descripcion"], **changes)


def invoke(api, client, operation, *, auth_headers=None, invalid=False):
    auth_headers = headers(api.records["ingeniería"]) if auth_headers is None else auth_headers
    if operation == "create":
        sent = sensitive_payload(api)
        if invalid:
            sent["titulo"] = ""
        return client.post("/tickets", json=sent, headers=auth_headers)
    if operation == "detail":
        ticket_id = api.markers["query"] if invalid else api.ticket["id"]
        return client.get(f"/tickets/{ticket_id}", headers=auth_headers)
    params = {"q": api.markers["query"]} if operation in ("search", "combined") else {}
    if operation == "combined":
        params.update(cliente=api.ticket["cliente"], categoria=api.ticket["categoria"],
                      prioridad=api.ticket["prioridad"], desde=api.ticket["fecha_creacion"],
                      hasta=api.ticket["fecha_creacion"], page=1, page_size=1)
    if invalid:
        params.update(page=0, cliente=api.markers["query"])
    return client.get("/tickets", params=params, headers=auth_headers)
