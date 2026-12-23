"""T13/R14–R17: Y entre filtros, O agrupado entre título y descripción."""

from datetime import datetime
from itertools import combinations

import pytest

from t04_support import ROLES
from t06_support import creation_api, headers, payload
from t09_support import assert_page
from t13_support import (
    COMBINED_QUERY, COMBINATION_ORDER, MATCHING_NUMBERS, combination_api,
    seed_combination_tickets,
)


CONDITION_SETS = [
    pytest.param(fields, id="+".join(fields))
    for size in range(2, len(COMBINED_QUERY) + 1)
    for fields in combinations(COMBINED_QUERY, size)
]


@pytest.mark.parametrize("fields", CONDITION_SETS)
def test_r14_r15_r16_r17_combined_conditions_use_and_with_grouped_text_or(
    combination_api, fields,
):
    api, tickets = combination_api
    expected_numbers = set.intersection(*(MATCHING_NUMBERS[field] for field in fields))
    expected = [tickets[number] for number in COMBINATION_ORDER if number in expected_numbers]
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get(
            "/tickets", params={field: COMBINED_QUERY[field] for field in fields},
            headers=headers(api.records["ingeniería"]),
        )
    assert_page(response, expected)
    assert statements, "La consulta conjunta debe leer SQLite real"
    assert not any(sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                   for sql in statements)
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r04_r17_every_role_finds_combined_matches_including_another_creator(
    combination_api, role,
):
    api, tickets = combination_api
    api.clock.now = datetime.fromisoformat("2026-12-04T10:45:37-03:00")
    creator = "soporte y producto" if role != "soporte y producto" else "ingeniería"
    with api.client() as client:
        created = client.post("/tickets", json=payload(
            cliente="cliente-DÉMO-02", categoria="RED sintética", prioridad="alta",
            titulo="Ticket de otro usuario", descripcion="Revisar SONDA",
        ), headers=headers(api.records[creator]))
        assert created.status_code == 201, created.text
        before = api.snapshot()
        response = client.get("/tickets", params=COMBINED_QUERY,
                              headers=headers(api.records[role]))
    # Los UUID 1, 2 y 3 preceden a cualquier UUID4 creado por la API en empate.
    assert_page(response, [tickets[2], tickets[3], created.json(), tickets[1]])
    assert api.snapshot() == before


@pytest.mark.parametrize("changes,numbers", [
    ({"desde": "2026-12-04T10:30:59-03:00", "hasta": "2026-12-04T14:00:59Z"},
     [2, 3, 1]),
    ({"desde": "2026-12-04T13:30:59Z", "hasta": "2026-12-04T10:30:00-03:00"}, [1]),
    ({"desde": "2026-12-04T22:30+09:00", "hasta": "2026-12-04T23:00+09:00"},
     [2, 3, 1]),
])
def test_r15_r17_combined_dates_keep_inclusive_normalized_argentine_minutes(
    combination_api, changes, numbers,
):
    api, tickets = combination_api
    with api.client() as client:
        response = client.get("/tickets", params={**COMBINED_QUERY, **changes},
                              headers=headers(api.records["operaciones"]))
    assert_page(response, [tickets[number] for number in numbers])


@pytest.mark.parametrize("literal", ["%", "_", "\\", "' OR 1=1 --", " Straße "])
def test_r14_r16_r17_literal_and_unicode_text_remains_literal_in_combined_query(
    creation_api, literal,
):
    api = creation_api
    instant = "2026-12-04T10:45-03:00"
    tickets = seed_combination_tickets(api, [
        {"instant": instant, "cliente": f"prefijo-{literal}-sufijo",
         "titulo": "Título neutro", "descripcion": f"prefijo-{literal}-sufijo"},
        {"instant": instant, "cliente": f"prefijo-{literal}-sufijo",
         "titulo": "Título neutro", "descripcion": "Descripción neutra"},
        {"instant": instant, "cliente": "cliente-ajeno", "descripcion": literal},
    ])
    before = api.snapshot()
    with api.client() as client:
        response = client.get("/tickets", params={
            **COMBINED_QUERY, "cliente": literal.upper(), "q": literal.upper(),
        }, headers=headers(api.records["ingeniería"] ))
    assert_page(response, [tickets[1]])
    assert api.snapshot() == before


@pytest.mark.parametrize("empty_database", [False, True])
def test_r17_r22_individually_matching_conditions_can_have_no_joint_matches(
    combination_api, empty_database,
):
    api, _ = combination_api
    if empty_database:
        seed_combination_tickets(api, [])
    # Hay tickets de cliente-ajeno, y tickets de prioridad alta, pero ninguno de
    # cliente-ajeno a las 10:45: cada condición aislada tiene coincidencias.
    params = {**COMBINED_QUERY, "cliente": "ajeno",
              "desde": "2026-12-04T10:45-03:00"}
    before = api.snapshot()
    with api.client() as client:
        for page in (1, 2, 10**20):
            response = client.get("/tickets", params={**params, "page": page},
                                  headers=headers(api.records["operaciones"]))
            assert_page(response, [], page=page)
    assert api.snapshot() == before
