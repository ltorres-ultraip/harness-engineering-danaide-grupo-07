"""R14/R16: el mismo contrato HTTP en SQLite y PostgreSQL, con expectativas explícitas."""

import sys
import unicodedata

import pytest
from sqlalchemy import text

from t15_support import assert_page, headers, payload


CASES = [
    pytest.param("\u1c89", "\u1c8a", True, id="unicode16-cyrillic-tje"),
    pytest.param("\ua7cb", "\u0264", True, id="unicode16-rams-horn"),
    pytest.param("Straße", "STRASSE", True, id="full-fold-expansion"),
    pytest.param("Σ", "ς", True, id="sigma"),
    pytest.param("Ñ", "ñ", True, id="enye"),
    pytest.param("İ", "i\u0307", True, id="dotted-i"),
    pytest.param("á", "a", False, id="accents-preserved"),
    pytest.param("é", "e\u0301", False, id="no-normalization"),
    pytest.param("%", "%", True, id="literal-percent"),
    pytest.param("_", "_", True, id="literal-underscore"),
    pytest.param("\\", "\\", True, id="literal-backslash"),
    pytest.param("%_\\' OR 1=1 --", "%_\\' OR 1=1 --", True, id="literal-sql-like-text"),
]


@pytest.mark.parametrize("field", ["cliente", "categoria", "titulo", "descripcion"])
@pytest.mark.parametrize("stored,query,matches", CASES)
@pytest.mark.parametrize("reverse", [False, True], ids=["forward", "reverse"])
def test_r14_r16_unicode_and_literal_substrings_in_both_directions(
    unicode_api, field, stored, query, matches, reverse,
):
    if reverse:
        stored, query = query, stored
    api = unicode_api
    values = payload(titulo="ZZZ", descripcion="ZZZ")
    values[field] = f"<<{stored}>>"
    found = api.database.seed(1, **values)
    values[field] = "ZZZ"
    api.database.seed(2, **values)
    before = api.database.snapshot()
    parameter = field if field in ("cliente", "categoria") else "q"
    with api.client() as client:
        response = client.get("/tickets", params={parameter: query}, headers=headers(api.records[1]))
    assert_page(response, [found] if matches else [])
    assert api.database.snapshot() == before


@pytest.mark.postgres
def test_t15_unicode_and_postgresql_versions_are_the_agreed_native_versions(pg_database):
    assert sys.version_info[:2] == (3, 14)
    assert unicodedata.unidata_version == "16.0.0"
    with pg_database.engine.connect() as connection:
        version, encoding, unicode = connection.execute(text(
            "SELECT current_setting('server_version_num')::int, "
            "current_setting('server_encoding'), unicode_version()"
        )).one()
        assert 180000 <= version < 190000
        assert encoding == "UTF8"
        assert unicode == "16.0"
        assert connection.execute(text(
            "SELECT collprovider FROM pg_collation WHERE collname = 'pg_unicode_fast'"
        )).scalar_one() == "b"


@pytest.mark.postgres
def test_t15_native_casefold_matches_for_every_postgresql_text_scalar(pg_database):
    # PostgreSQL text excluye NUL; UTF-8 válido excluye los surrogates.
    # Lotes acotados: no se escriben filas ni se guardan copias del texto.
    with pg_database.engine.connect() as connection:
        for start in range(1, 0x110000, 16384):
            sample = "".join(chr(cp) for cp in range(start, min(start + 16384, 0x110000))
                             if not 0xD800 <= cp <= 0xDFFF)
            actual = connection.execute(text(
                'SELECT casefold(CAST(:sample AS text) COLLATE "pg_unicode_fast")'
            ), {"sample": sample}).scalar_one()
            assert actual == sample.casefold(), f"Casefold diferente en lote U+{start:04X}"
