"""T03: R5 en persistencia; la creación HTTP protegida corresponde a T06."""

from sqlalchemy.orm import Session

from t03_support import FIXED_NOW, prepare_model, ticket_input


def test_r05_preserves_all_input_fields_between_closed_sessions(db_session):
    Ticket = prepare_model(db_session)
    engine = db_session.get_bind()
    payload = ticket_input()

    with Session(engine) as writer:
        ticket = Ticket.from_create(payload, clock=lambda: FIXED_NOW)
        writer.add(ticket)
        writer.commit()
        ticket_id = ticket.id

    with Session(engine) as reader:
        stored = reader.get(Ticket, ticket_id)
        assert stored is not None
        assert {name: getattr(stored, name) for name in type(payload).model_fields} == payload.model_dump()


def test_r05_preserves_maximum_length_unicode_text_without_truncation(db_session):
    Ticket = prepare_model(db_session)
    payload = ticket_input(
        cliente="ñ" * 255,
        categoria="💧" * 255,
        titulo="ñ" * 200,
        descripcion="💧" * 32_767,
    )
    engine = db_session.get_bind()

    with Session(engine) as writer:
        ticket = Ticket.from_create(payload, clock=lambda: FIXED_NOW)
        writer.add(ticket)
        writer.commit()
        ticket_id = ticket.id

    with Session(engine) as reader:
        stored = reader.get(Ticket, ticket_id)
        assert stored is not None
        assert {name: getattr(stored, name) for name in type(payload).model_fields} == payload.model_dump()
