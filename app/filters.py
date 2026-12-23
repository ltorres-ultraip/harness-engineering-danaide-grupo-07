"""Filtros de campos calculados en SQL, sin copias persistidas del texto."""

from sqlalchemy import event, func, literal, or_

from app.models import Ticket


def register_sqlite_casefold(engine):
    if engine.dialect.name != "sqlite":
        return

    @event.listens_for(engine, "connect")
    def register(connection, connection_record):
        # El pool puede abrir varias conexiones durante la vida de la instancia.
        connection.create_function(
            "unicode_casefold", 1,
            lambda value: value.casefold() if value is not None else None,
            deterministic=True,
        )


def field_conditions(*, cliente, categoria, prioridad, dialect_name):
    conditions = []
    for column, value in ((Ticket.cliente, cliente), (Ticket.categoria, categoria)):
        if value is None:
            continue
        if dialect_name == "postgresql":
            # Transformar ambos operandos con las mismas reglas del servidor.
            folded_column = func.casefold(column.collate("pg_unicode_fast"))
            folded_value = func.casefold(literal(value).collate("pg_unicode_fast"))
            position = func.strpos(folded_column, folded_value)
        else:
            position = func.instr(func.unicode_casefold(column), func.unicode_casefold(value))
        # La búsqueda de posición trata %, _ y barras como texto literal.
        conditions.append(position > 0)
    if prioridad is not None:
        conditions.append(Ticket.prioridad == prioridad)
    return conditions


def text_search_condition(value, *, dialect_name):
    matches = []
    for column in (Ticket.titulo, Ticket.descripcion):
        if dialect_name == "postgresql":
            folded_column = func.casefold(column.collate("pg_unicode_fast"))
            folded_value = func.casefold(literal(value).collate("pg_unicode_fast"))
            position = func.strpos(folded_column, folded_value)
        else:
            position = func.instr(func.unicode_casefold(column), func.unicode_casefold(value))
        matches.append(position > 0)
    # Una sola condición O conserva una fila por ticket, incluso si coinciden ambos textos.
    return or_(*matches)
