"""T10/R14: subcadenas, Unicode y prioridades sobre los campos solicitados."""

import pytest

from t04_support import ROLES
from t06_support import creation_api, headers
from t09_support import assert_page
from t10_support import field_filter_api, seed_tickets


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("field,value,numbers", [
    ("cliente", "DEMO", [7, 5, 1, 2]),
    ("cliente", "demo", [7, 5, 1, 2]),
    ("cliente", "cliente-demo-01", [1]),
    ("categoria", "RED", [7, 6, 1, 2]),
    ("categoria", "red", [7, 6, 1, 2]),
    ("categoria", "Problemas de red", [1]),
    ("prioridad", "crítica", [5, 1]),
    ("prioridad", "alta", [6, 2]),
    ("prioridad", "media", [7, 3]),
    ("prioridad", "baja", [8, 4]),
])
def test_r04_r14_individual_filter_selects_only_its_field_for_every_role(
    field_filter_api, role, field, value, numbers,
):
    api, tickets = field_filter_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get("/tickets", params={field: value},
                              headers=headers(api.records[role]))

    assert_page(response, [tickets[number] for number in numbers])
    assert statements, "La selección debe consultar persistencia real"
    assert not any(sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                   for sql in statements)
    assert api.snapshot() == before


@pytest.mark.parametrize("field", ["cliente", "categoria"])
@pytest.mark.parametrize("stored,distractor,query", [
    ("ÑANDÚ", "NANDU", "ñandú"),
    ("ÁRBOL", "ARBOL", "árbol"),
    ("Straße", "Strase", "STRASSE"),
    ("Σ", "S", "ς"),
    ("100%", "100X", "%"),
    ("red_demo", "redXdemo", "_"),
    ("ruta\\demo", "ruta/demo", "\\"),
    ("' OR 1=1 --", "sin texto SQL", "' OR 1=1 --"),
    (" DEMO ", "DEMO", " DEMO "),
    ("💧", "☀", "💧"),
])
def test_r14_unicode_casefold_and_literal_substrings_preserve_original_text(
    creation_api, field, stored, distractor, query,
):
    api = creation_api
    tickets = seed_tickets(api, [{field: f"prefijo-{value}-sufijo"}
                                for value in (stored, distractor)])
    before = api.snapshot()
    with api.client() as client:
        # La comparación debe funcionar también tras reconstruir la aplicación.
        response = client.get("/tickets", params={field: query},
                              headers=headers(api.records["ingeniería"]))
    assert_page(response, [tickets[1]])
    with api.client() as restarted:
        repeated = restarted.get("/tickets", params={field: query},
                                 headers=headers(api.records["ingeniería"]))
    assert_page(repeated, [tickets[1]])
    assert api.snapshot() == before


@pytest.mark.parametrize("field,query", [
    ("cliente", "sin-coincidencia-t10"),
    ("categoria", "sin-coincidencia-t10"),
    ("prioridad", "alta"),
])
def test_r14_r22_filter_without_matches_returns_empty_collection(creation_api, field, query):
    api = creation_api
    # El ticket previo tiene prioridad media y no contiene el marcador.
    before = api.snapshot()
    with api.client() as client:
        response = client.get("/tickets", params={field: query},
                              headers=headers(api.records["operaciones"]))
    assert_page(response, [])
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
def test_r14_omitted_filters_remain_optional_and_do_not_restrict_listing(field_filter_api, role):
    api, tickets = field_filter_api
    before = api.snapshot()
    with api.client() as client:
        response = client.get("/tickets", headers=headers(api.records[role]))
    assert_page(response, [tickets[number] for number in [7, 8, 4, 5, 6, 1, 2, 3]])
    assert api.snapshot() == before


@pytest.mark.parametrize("field,value,numbers", [
    ("cliente", "DEMO", [7, 5, 1, 2]),
    ("categoria", "RED", [7, 6, 1, 2]),
    ("prioridad", "alta", [6, 2]),
])
@pytest.mark.parametrize("page", [1, 2, 3])
def test_r14_r18_r21_r25_single_filter_keeps_order_total_and_pagination(
    field_filter_api, field, value, numbers, page,
):
    api, tickets = field_filter_api
    before = api.snapshot()
    with api.client() as client:
        response = client.get(
            "/tickets", params={field: value, "page": page, "page_size": 3},
            headers=headers(api.records["ingeniería"]),
        )
    assert_page(response, [tickets[number] for number in numbers], page=page, page_size=3)
    assert api.snapshot() == before
