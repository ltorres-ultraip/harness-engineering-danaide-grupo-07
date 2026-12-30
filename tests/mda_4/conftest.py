"""HTTP sintético con autenticación y persistencia reales; reloj SLA separado."""

from contextlib import contextmanager
from datetime import datetime
from importlib import reload
from types import SimpleNamespace

from fastapi.testclient import TestClient
import pytest

from t04_support import ControlledClock
from t06_support import creation_api


@pytest.fixture
def sla_api(creation_api, monkeypatch):
    referencia = ControlledClock(datetime.fromisoformat("2026-12-04T10:16:01-03:00"))

    @contextmanager
    def client():
        import app.main as main

        application = reload(main).app
        registro, = [item for item in application.user_middleware
                     if item.cls.__module__ == "app.sla_http"]
        # Inyectar únicamente el reloj del middleware antes de construir el stack.
        monkeypatch.setitem(registro.kwargs, "clock", referencia)
        with TestClient(application) as connection:
            yield connection

    return SimpleNamespace(datos=creation_api, referencia=referencia, client=client)
