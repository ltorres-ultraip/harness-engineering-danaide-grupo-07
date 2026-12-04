"""T03: invariantes iniciales persistidas para las cuatro prioridades."""

import pytest
from sqlalchemy.orm import Session

from t03_support import FIXED_NOW, prepare_model, ticket_input


@pytest.mark.parametrize("priority", ["crítica", "alta", "media", "baja"])
def test_r07_all_priorities_start_open_at_level_one_and_unassigned(db_session, priority):
    Ticket = prepare_model(db_session)
    engine = db_session.get_bind()

    with Session(engine) as writer:
        ticket = Ticket.from_create(ticket_input(prioridad=priority), clock=lambda: FIXED_NOW)
        writer.add(ticket)
        writer.commit()
        ticket_id = ticket.id

    with Session(engine) as reader:
        stored = reader.get(Ticket, ticket_id)
        assert stored is not None
        assert stored.prioridad == priority
        assert stored.estado == "abierto"
        assert stored.nivel_soporte == 1
        assert stored.asignacion is None
