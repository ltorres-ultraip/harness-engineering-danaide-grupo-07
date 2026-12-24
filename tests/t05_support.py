"""Ayudas de T05: dependencia propuesta, sin implementar permisos ni rutas reales.

Contrato para GREEN: require_permission(authenticator, operation) devuelve una
dependencia FastAPI que lee Authorization, usa Authenticator de T04 y devuelve
Identity si permite create/read, o lanza HTTPException con ErrorResponse.
Las importaciones locales permiten recolectar los tests sin el módulo nuevo.
"""

from datetime import timedelta

from fastapi import Depends, FastAPI
from sqlalchemy import text

from t04_support import ISSUED_AT, ControlledClock, configure, identity_record, load_auth


def permission_dependency(monkeypatch, role, operation):
    record = identity_record("usuario-demo-t05", role)
    configure(monkeypatch, [record])
    auth = load_auth(ControlledClock(ISSUED_AT + timedelta(hours=1)))

    from app.authorization import require_permission

    return record, require_permission(auth, operation)


def probe_application(permission, engine):
    """Sonda aislada: SQL real solo después de resolver la autorización.

    No usa app.main ni crea endpoints o tablas de tickets. El evento SQL que
    registran los tests comprueba acceso efectivo, además del estado HTTP.
    """
    application = FastAPI()

    def protected_storage(identity=Depends(permission)):
        with engine.connect() as connection:
            assert connection.execute(text("SELECT 1")).scalar_one() == 1
        return identity

    @application.post("/probe")
    def probe(identity=Depends(protected_storage)):
        return {"identity": identity.identity, "role": identity.role}

    return application
