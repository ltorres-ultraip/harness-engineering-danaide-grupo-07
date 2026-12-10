"""T07/R12 y D2/D4: ausencia e identificadores con formato inválido."""

from uuid import UUID

import pytest

from t04_support import ROLES
from t06_support import assert_error, creation_api, headers


@pytest.mark.parametrize("role", ROLES)
def test_r12_unknown_uuid_returns_clear_common_not_found_error(creation_api, role):
    api = creation_api
    unknown = str(UUID(int=0))
    before = api.snapshot()
    assert unknown not in before
    with api.client() as client, api.capture_sql() as statements:
        response = client.get(f"/tickets/{unknown}", headers=headers(api.records[role]))

    assert response.status_code == 404, response.text
    assert isinstance(response.json().get("detail"), dict), (
        "La ausencia debe usar ErrorResponse, no el 404 genérico de ruta inexistente"
    )
    errors = assert_error(response, 404)
    message = errors[0].message.casefold()
    assert "ticket" in message and ("no existe" in message or "no se encontr" in message)
    assert statements, "Un UUID válido debe buscarse en la persistencia"
    for ticket in before.values():
        assert ticket["descripcion"] not in response.text
    assert api.snapshot() == before


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("invalid_id", ["no-es-uuid", "123", "null",
                                        "00000000-0000-0000-0000-00000000000g"])
def test_t07_invalid_uuid_returns_422_for_id_before_storage(creation_api, role, invalid_id):
    api = creation_api
    before = api.snapshot()
    with api.client() as client, api.capture_sql() as statements:
        response = client.get(f"/tickets/{invalid_id}", headers=headers(api.records[role]))

    assert_error(response, 422, field="id")
    assert statements == [], "Un identificador inválido no debe consultar tickets"
    assert api.snapshot() == before
