"""Punto de entrada de la aplicación FastAPI."""

from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from app.auth import AuthConfigurationError, Authenticator
from app.authorization import require_permission
from app.filters import register_sqlite_casefold
from app.tickets import detail_router, list_router, router, validation_error_response


@asynccontextmanager
async def lifespan(application: FastAPI):
    # Una instantánea por instancia; no recargar credenciales por solicitud.
    application.state.create_permission = None
    application.state.read_permission = None
    application.state.engine = None
    try:
        authenticator = Authenticator.from_env()
    except AuthConfigurationError:
        # OpenAPI sigue disponible; las operaciones protegidas fallan cerradas.
        pass
    else:
        application.state.create_permission = require_permission(authenticator, "create")
        application.state.read_permission = require_permission(authenticator, "read")

    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        try:
            # No conecta ni crea tablas: el esquema se prepara mediante Alembic.
            application.state.engine = create_engine(
                database_url, echo=False, hide_parameters=True,
            )
            register_sqlite_casefold(application.state.engine)
        except (SQLAlchemyError, ImportError):
            # No propagar una URL que pueda contener credenciales.
            pass

    try:
        yield
    finally:
        if application.state.engine is not None:
            application.state.engine.dispose()


app = FastAPI(title="Mesa de Ayuda", lifespan=lifespan)
app.add_exception_handler(RequestValidationError, validation_error_response)
app.include_router(router)
app.include_router(detail_router)
app.include_router(list_router)
