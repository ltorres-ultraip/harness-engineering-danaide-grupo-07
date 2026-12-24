"""T06: creación HTTP protegida y persistencia de los campos completos."""

from concurrent.futures import ThreadPoolExecutor

import pytest

from t06_support import assert_created, creation_api, headers, payload


@pytest.mark.parametrize("role", ["soporte y producto", "ingeniería"])
@pytest.mark.parametrize("priority", ["crítica", "alta", "media", "baja"])
def test_r03_r05_r06_r07_http_creation_returns_complete_committed_ticket(
    creation_api, role, priority,
):
    api = creation_api
    sent = payload(prioridad=priority)
    before = api.snapshot()
    with api.client() as client:
        response = client.post("/tickets", json=sent, headers=headers(api.records[role]))
    assert_created(api, response, sent, before)


@pytest.mark.parametrize("maximum", [False, True], ids=["one-character", "unicode-maxima"])
def test_r05_r09_http_accepts_character_boundaries_without_truncation(creation_api, maximum):
    api = creation_api
    sent = payload(**{name: "💧" * (limit if maximum else 1)
                      for name, limit in [("cliente", 255), ("categoria", 255),
                                          ("titulo", 200), ("descripcion", 32_767)]})
    before = api.snapshot()
    with api.client() as client:
        response = client.post("/tickets", json=sent,
                               headers=headers(api.records["ingeniería"]))
    assert_created(api, response, sent, before)


@pytest.mark.parametrize("parallel", [False, True], ids=["consecutive", "parallel"])
def test_r05_r06_http_identical_requests_commit_one_row_per_distinct_id(creation_api, parallel):
    api = creation_api
    before = api.snapshot()
    sent = payload()
    with api.client() as client:
        def create(_):
            return client.post("/tickets", json=sent,
                               headers=headers(api.records["ingeniería"]))

        if parallel:
            with ThreadPoolExecutor(max_workers=4) as workers:
                responses = list(workers.map(create, range(4)))
        else:
            responses = [create(i) for i in range(4)]
    assert all(response.status_code == 201 for response in responses)
    bodies = [response.json() for response in responses]
    assert len({body["id"] for body in bodies}) == 4
    expected = before.copy()
    for response in responses:
        # Comprobar cada registro y los campos del contrato, además de unicidad.
        body = response.json()
        assert_created(api, response, sent,
                       {key: value for key, value in api.snapshot().items() if key != body["id"]})
        expected[body["id"]] = body
    assert api.snapshot() == expected
