"""Punto de entrada de la aplicación FastAPI."""

from contextlib import asynccontextmanager
import logging
import os

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from app.auth import AuthConfigurationError, Authenticator
from app.authorization import require_permission
from app.filters import register_sqlite_casefold
from app.sla_http import ReferenciaSLAMiddleware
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
            # hide_parameters no oculta las filas que SQLAlchemy emite en DEBUG.
            # Silenciar solo el logger propio del motor de esta API.
            logging.getLogger("sqlalchemy.engine.Engine.mesa_de_ayuda").disabled = True
            application.state.engine = create_engine(
                database_url, echo=False, hide_parameters=True,
                logging_name="mesa_de_ayuda",
            )
            register_sqlite_casefold(application.state.engine)
        except (SQLAlchemyError, ImportError, ValueError):
            # No propagar una URL que pueda contener credenciales.
            pass

    try:
        yield
    finally:
        if application.state.engine is not None:
            application.state.engine.dispose()


app = FastAPI(title="Mesa de Ayuda", lifespan=lifespan)
app.add_middleware(ReferenciaSLAMiddleware)
app.add_exception_handler(RequestValidationError, validation_error_response)
app.include_router(router)
app.include_router(detail_router)
app.include_router(list_router)
