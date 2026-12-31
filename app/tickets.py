"""Creación, detalle y listado protegidos de tickets de MDA-1 · T06–T12."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import AfterValidator, BaseModel, BeforeValidator
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.auth import Identity
from app.filters import field_conditions, text_search_condition
from app.models import ARGENTINA, Ticket
from app.schemas import (
    DetalleSLA, ErrorResponse, Priority, ResumenSLA, TicketCreate, TicketDetail,
    TicketDetailSLA, TicketListItemSLA, TicketListSLA, validate_no_nul,
)
from app.sla import HitosSLA, evaluar_sla


class OperationError(BaseModel):
    detail: ErrorResponse


class ValidationErrors(BaseModel):
    detail: list[ErrorResponse]


async def validation_error_response(request: Request, exc: RequestValidationError):
    # Solo código, mensaje y campo: excluir input, cuerpo y contexto de errores.
    errors = []
    for error in exc.errors():
        location = error["loc"]
        field = ".".join(str(part) for part in location[1:]) or None
        message = (
            "El cuerpo debe contener JSON válido."
            if error["type"] == "json_invalid"
            else error["msg"]
        )
        errors.append(ErrorResponse(code=error["type"], message=message, field=field))
    return JSONResponse(status_code=422, content=ValidationErrors(detail=errors).model_dump())


def authorize_creation(
    request: Request,
    authorization: Annotated[str | None, Header()] = None,
) -> Identity:
    identity = getattr(request.state, "creation_identity", None)
    if identity is not None:
        return identity
    permission = request.app.state.create_permission
    if permission is None:
        raise HTTPException(
            status_code=503,
            detail=ErrorResponse(
                code="configuration_error",
                message="La configuración de autenticación no está disponible.",
            ).model_dump(),
        )
    identity = permission(authorization=authorization)
    request.state.creation_identity = identity
    return identity


class ProtectedCreationRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def protected(request: Request):
            # FastAPI decodifica JSON antes de resolver las dependencias.
            # Autorizar primero preserva 401/403 incluso con cuerpos malformados.
            # La dependencia reutiliza la identidad de esta misma solicitud.
            authorize_creation(request, authorization=request.headers.get("Authorization"))
            try:
                return await handler(request)
            except StarletteHTTPException as exc:
                if exc.status_code != 400:
                    raise
                # Un cuerpo no decodificable también usa el error común 422.
                raise RequestValidationError([
                    {"type": "json_invalid", "loc": ("body",),
                     "msg": "El cuerpo debe contener JSON válido."},
                ]) from None

        return protected


router = APIRouter(route_class=ProtectedCreationRoute)


@router.post(
    "/tickets",
    status_code=201,
    response_model=TicketDetail,
    dependencies=[Depends(authorize_creation)],
    responses={
        401: {"model": OperationError},
        403: {"model": OperationError},
        422: {"model": ValidationErrors},
        500: {"model": OperationError},
        503: {"model": OperationError},
    },
)
def create_ticket(payload: TicketCreate, request: Request) -> TicketDetail:
    engine = request.app.state.engine
    if engine is None:
        raise HTTPException(
            status_code=503,
            detail=ErrorResponse(
                code="configuration_error",
                message="La configuración de persistencia no está disponible.",
            ).model_dump(),
        )
    try:
        with Session(engine) as session:
            with session.begin():
                ticket = Ticket.from_create(payload)
                session.add(ticket)
                session.flush()
                result = TicketDetail.model_validate(ticket, from_attributes=True)
        # La transacción ya hizo commit. La respuesta no necesita otra consulta.
        return result
    except SQLAlchemyError:
        # El contexto transaccional hace rollback antes de devolver el error.
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                code="persistence_error",
                message="No se pudo registrar el ticket.",
            ).model_dump(),
        ) from None


def authorize_read(
    request: Request,
    authorization: Annotated[str | None, Header()] = None,
) -> Identity:
    permission = request.app.state.read_permission
    if permission is None:
        raise HTTPException(
            status_code=503,
            detail=ErrorResponse(
                code="configuration_error",
                message="La configuración de autenticación no está disponible.",
            ).model_dump(),
        )
    return permission(authorization=authorization)


# El detalle aplica el permiso de lectura, separado del adaptador de creación
# que autoriza antes de decodificar un cuerpo JSON.
detail_router = APIRouter()


def leer_hitos_sla(ticket: Ticket) -> HitosSLA:
    """El esquema actual no registra eventos válidos de respuesta/cierre.

    MDA-2/3 integrarán sus eventos persistidos; estado, nivel y asignación
    no constituyen hitos de atención.
    """
    return HitosSLA(primera_respuesta=None, resolucion=None)


@detail_router.get(
    "/tickets/{id}",
    response_model=TicketDetailSLA,
    dependencies=[Depends(authorize_read)],
    responses={
        401: {"model": OperationError},
        404: {"model": OperationError},
        422: {"model": ValidationErrors},
        500: {"model": OperationError},
        503: {"model": OperationError},
    },
)
def get_ticket(id: UUID, request: Request) -> TicketDetailSLA:
    engine = request.app.state.engine
    if engine is None:
        raise HTTPException(
            status_code=503,
            detail=ErrorResponse(
                code="configuration_error",
                message="La configuración de persistencia no está disponible.",
            ).model_dump(),
        )
    try:
        with Session(engine) as session, session.begin():
            ticket = session.get(Ticket, id)
            if ticket is None:
                raise HTTPException(
                    status_code=404,
                    detail=ErrorResponse(
                        code="ticket_not_found",
                        message="El ticket no existe.",
                        field="id",
                    ).model_dump(),
                )
            resultado = evaluar_sla(
                prioridad=ticket.prioridad,
                fecha_creacion=ticket.fecha_creacion,
                hitos=leer_hitos_sla(ticket),
                referencia=request.state.sla_referencia,
            )
            return TicketDetailSLA(
                **TicketDetail.model_validate(ticket, from_attributes=True).model_dump(),
                sla=DetalleSLA.model_validate(resultado),
            )
    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                code="persistence_error",
                message="No se pudo consultar el ticket.",
            ).model_dump(),
        ) from None


list_router = APIRouter()


def validate_filter_text(value: str) -> str:
    if not value.strip():
        raise ValueError("El filtro no puede estar vacío ni contener solo espacios.")
    return validate_no_nul(value)


FilterText = Annotated[str, AfterValidator(validate_filter_text)]


def parse_date_filter(value: str) -> datetime:
    validate_no_nul(value)
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError
        return parsed.astimezone(ARGENTINA).replace(second=0, microsecond=0)
    except (ValueError, OverflowError):
        raise ValueError(
            "La fecha debe incluir fecha y hora ISO 8601 con zona horaria explícita."
        ) from None


FilterDate = Annotated[datetime, BeforeValidator(parse_date_filter)]


@list_router.get(
    "/tickets",
    response_model=TicketListSLA,
    dependencies=[Depends(authorize_read)],
    responses={
        401: {"model": OperationError},
        422: {"model": ValidationErrors},
        500: {"model": OperationError},
        503: {"model": OperationError},
    },
)
def list_tickets(
    request: Request,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    cliente: Annotated[FilterText | None, Query()] = None,
    categoria: Annotated[FilterText | None, Query()] = None,
    prioridad: Annotated[Priority | None, Query()] = None,
    desde: Annotated[FilterDate | None, Query()] = None,
    hasta: Annotated[FilterDate | None, Query()] = None,
    q: Annotated[FilterText | None, Query()] = None,
) -> TicketListSLA:
    if desde is not None and hasta is not None and desde > hasta:
        raise RequestValidationError([
            {"type": "value_error", "loc": ("query", "hasta"),
             "msg": "El límite hasta debe ser igual o posterior a desde."},
        ])
    engine = request.app.state.engine
    if engine is None:
        raise HTTPException(
            status_code=503,
            detail=ErrorResponse(
                code="configuration_error",
                message="La configuración de persistencia no está disponible.",
            ).model_dump(),
        )
    try:
        conditions = field_conditions(
            cliente=cliente, categoria=categoria, prioridad=prioridad,
            dialect_name=engine.dialect.name,
        )
        # TicketDateTime enlaza los extremos como UTC en ambos motores.
        # La misma lista de condiciones gobierna el conteo y la selección.
        if desde is not None:
            conditions.append(Ticket.fecha_creacion >= desde)
        if hasta is not None:
            conditions.append(Ticket.fecha_creacion <= hasta)
        if q is not None:
            conditions.append(text_search_condition(q, dialect_name=engine.dialect.name))
        with Session(engine) as session, session.begin():
            total = session.execute(
                select(func.count()).select_from(Ticket).where(*conditions)
            ).scalar_one()
            offset = (page - 1) * page_size
            # Una página válida puede exceder el rango entero del motor SQL.
            # El conteo permite devolverla vacía sin enviar ese offset al motor.
            if offset >= total:
                return TicketListSLA(items=[], total=total)
            tickets = session.scalars(
                select(Ticket).where(*conditions)
                .order_by(Ticket.fecha_creacion.desc(), Ticket.id.asc())
                .offset(offset).limit(page_size)
            )
            items = []
            for ticket in tickets:
                resultado = evaluar_sla(
                    prioridad=ticket.prioridad,
                    fecha_creacion=ticket.fecha_creacion,
                    hitos=leer_hitos_sla(ticket),
                    referencia=request.state.sla_referencia,
                )
                items.append(TicketListItemSLA(
                    **TicketDetail.model_validate(ticket, from_attributes=True).model_dump(),
                    sla=ResumenSLA.model_validate(resultado),
                ))
            return TicketListSLA(items=items, total=total)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                code="persistence_error",
                message="No se pudo consultar el listado de tickets.",
            ).model_dump(),
        ) from None
