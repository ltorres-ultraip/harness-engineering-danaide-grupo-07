"""T12/R16: subcadenas literales en título O descripción, con Unicode."""

import pytest

from t04_support import ROLES
from t06_support import creation_api, headers
from t09_support import assert_page
from t12_support import search_api, seed_search_tickets


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("query,numbers", [
    ("IMPRESORA", [5, 6, 1, 2, 3]),
    ("impresora", [5, 6, 1, 2, 3]),
    ("mPrEs", [5, 6, 1, 2, 3]),
    ("Impresora sin conexión", [1]),
    ("laboratorio SINTÉTICO", [2]),
    ("preimpresorasufijo", [5]),
    ("prefijoimpresorasufijo", [6]),
])
def test_r04_r16_partial_search_uses_title_or_description_for_every_role(
    search_api, role, query, numbers,
):
    api, tickets = search_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={"q": query},
                              headers=headers(api.records[role]))
    body = assert_page(response, [tickets[number] for number in numbers])
    assert len({item["id"] for item in body["items"]}) == len(numbers)
    assert statements, "La búsqueda debe consultar persistencia real"
    assert not any(sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                   for sql in statements)
    assert api.snapshot() == before


@pytest.mark.parametrize("field", ["titulo", "descripcion"])
@pytest.mark.parametrize("stored,distractor,query", [
    ("ÑANDÚ", "NANDU", "ñandú"),
    ("ÁRBOL", "ARBOL", "árbol"),
    ("Straße", "Strase", "STRASSE"),
    ("STRASSE", "Strase", "Straße"),
    ("Σ", "S", "ς"),
    ("100%", "100X", "%"),
    ("red_demo", "redXdemo", "_"),
    ("ruta\\demo", "ruta/demo", "\\"),
    ("' OR 1=1 --", "sin texto SQL", "' OR 1=1 --"),
    (" DEMO ", "DEMO", " DEMO "),
    ("💧", "☀", "💧"),
])
def test_r16_unicode_casefold_and_literal_search_preserve_original_text(
    creation_api, field, stored, distractor, query,
):
    api = creation_api
    tickets = seed_search_tickets(api, [
        {field: f"prefijo-{stored}-sufijo"},
        {field: f"prefijo-{distractor}-sufijo"},
    ])
    before = api.snapshot()
    with api.client() as client:
        response = client.get("/tickets", params={"q": query},
                              headers=headers(api.records["ingeniería"]))
    assert_page(response, [tickets[1]])
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r16_match_in_both_fields_returns_one_ticket_and_counts_it_once(search_api, role):
    api, tickets = search_api
    with api.client() as client:
        response = client.get("/tickets", params={"q": "impresora"},
                              headers=headers(api.records[role]))
    body = assert_page(response, [tickets[number] for number in [5, 6, 1, 2, 3]])
    matched_id = tickets[3]["id"]
    assert sum(item["id"] == matched_id for item in body["items"]) == 1


def test_r16_search_reads_the_end_of_a_maximum_length_description(creation_api):
    api = creation_api
    marker = "MARCADOR-FINAL-T12"
    description = "x" * (32_767 - len(marker)) + marker
    tickets = seed_search_tickets(api, [
        {"descripcion": description},
        {"descripcion": "x" * 32_767},
    ])
    with api.client() as client:
        response = client.get("/tickets", params={"q": marker.lower()},
                              headers=headers(api.records["ingeniería"]))
    assert_page(response, [tickets[1]])
    assert api.snapshot()[tickets[1]["id"]]["descripcion"] == description


def test_r16_search_remains_available_after_application_restart(search_api):
    api, tickets = search_api
    before = api.snapshot()
    for _ in range(2):
        with api.client() as client:
            response = client.get("/tickets", params={"q": "IMPRESORA"},
                                  headers=headers(api.records["operaciones"]))
        assert_page(response, [tickets[number] for number in [5, 6, 1, 2, 3]])
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r16_omitted_search_does_not_restrict_listing(search_api, role):
    api, tickets = search_api
    with api.client() as client:
        response = client.get("/tickets", headers=headers(api.records[role]))
    assert_page(response, [tickets[number] for number in [4, 5, 6, 1, 2, 3]])
