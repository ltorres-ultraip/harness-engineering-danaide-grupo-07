"""T03: UUID e instante generado con reloj controlado, sin rutas HTTP."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from uuid import UUID
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from t03_support import FIXED_NOW, prepare_model, ticket_input


ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")


def test_r06_generates_distinct_uuids_for_identical_input_in_the_same_minute(db_session):
    Ticket = prepare_model(db_session)
    engine = db_session.get_bind()
    identifiers = []

    for _ in range(2):
        with Session(engine) as writer:
            ticket = Ticket.from_create(ticket_input(), clock=lambda: FIXED_NOW)
            writer.add(ticket)
            writer.commit()
            assert isinstance(ticket.id, UUID)
            identifiers.append(ticket.id)

    assert len(set(identifiers)) == 2
    with Session(engine) as reader:
        assert set(reader.scalars(select(Ticket.id))) == set(identifiers)
        assert reader.scalar(select(func.count()).select_from(Ticket)) == 2


def test_r06_database_rejects_duplicate_identifier(db_session):
    Ticket = prepare_model(db_session)
    first = Ticket.from_create(ticket_input(), clock=lambda: FIXED_NOW)
    db_session.add(first)
    db_session.commit()
    ticket_id = first.id

    with Session(db_session.get_bind()) as writer:
        duplicate = Ticket.from_create(ticket_input(), clock=lambda: FIXED_NOW)
        duplicate.id = ticket_id
        writer.add(duplicate)
        with pytest.raises(IntegrityError):
            writer.commit()
        writer.rollback()

    with Session(db_session.get_bind()) as reader:
        assert reader.scalar(select(func.count()).select_from(Ticket)) == 1
        assert reader.get(Ticket, ticket_id) is not None


def test_r06_parallel_creations_persist_one_row_per_distinct_uuid(db_session):
    Ticket = prepare_model(db_session)
    engine = db_session.get_bind()

    def create_one(_):
        with Session(engine) as writer:
            ticket = Ticket.from_create(ticket_input(), clock=lambda: FIXED_NOW)
            writer.add(ticket)
            writer.commit()
            return ticket.id

    with ThreadPoolExecutor(max_workers=4) as workers:
        identifiers = list(workers.map(create_one, range(4)))

    assert all(isinstance(identifier, UUID) for identifier in identifiers)
    assert len(set(identifiers)) == 4
    with Session(engine) as reader:
        assert set(reader.scalars(select(Ticket.id))) == set(identifiers)
        assert reader.scalar(select(func.count()).select_from(Ticket)) == 4


@pytest.mark.parametrize(
    "instant,expected_local",
    [
        ("2026-12-04T13:30:47.123456+00:00", "2026-12-04T10:30:00-03:00"),
        ("2026-12-05T01:30:59.999999+00:00", "2026-12-04T22:30:00-03:00"),
        ("2026-12-04T13:31:00+00:00", "2026-12-04T10:31:00-03:00"),
        ("2026-12-05T10:30:25+09:00", "2026-12-04T22:30:00-03:00"),
    ],
    ids=["seconds-and-microseconds", "previous-local-day", "exact-minute", "non-utc-clock"],
)
def test_r06_argentine_minute_survives_reload_and_is_stored_as_utc(
    db_session, instant, expected_local
):
    Ticket = prepare_model(db_session)
    engine = db_session.get_bind()
    now = datetime.fromisoformat(instant)
    expected = datetime.fromisoformat(expected_local)

    with Session(engine) as writer:
        ticket = Ticket.from_create(ticket_input(), clock=lambda: now)
        writer.add(ticket)
        writer.commit()
        ticket_id = ticket.id

    with Session(engine) as reader:
        stored = reader.get(Ticket, ticket_id)
        assert stored is not None
        actual = stored.fecha_creacion
        assert actual.tzinfo is not None
        assert actual.isoformat() == expected_local
        assert actual.astimezone(ARGENTINA) == expected
        assert actual.second == actual.microsecond == 0

        # SQLite no conserva zonas nativamente: el valor SQL debe representar UTC.
        raw = reader.execute(text("SELECT fecha_creacion FROM tickets")).scalar_one()
        persisted = datetime.fromisoformat(raw) if isinstance(raw, str) else raw
        if persisted.tzinfo is None:
            persisted = persisted.replace(tzinfo=timezone.utc)
        assert persisted.utcoffset() == timedelta(0)
        assert persisted == expected.astimezone(timezone.utc)


def test_r06_default_clock_records_the_current_system_minute(db_session):
    Ticket = prepare_model(db_session)
    before = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    ticket = Ticket.from_create(ticket_input())
    db_session.add(ticket)
    db_session.commit()
    db_session.refresh(ticket)
    after = datetime.now(timezone.utc).replace(second=0, microsecond=0)

    actual = ticket.fecha_creacion
    assert actual.tzinfo is not None
    assert before <= actual.astimezone(timezone.utc) <= after
    assert actual.utcoffset() == actual.astimezone(ARGENTINA).utcoffset()
    assert actual.second == actual.microsecond == 0
