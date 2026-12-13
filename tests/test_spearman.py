import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'x': [1, 2, 3], 'y': [9, 4, 1]}, -1), ({'x': [1, 1, 3], 'y': [1, 2, 3]}, 0.8660254037844386), ({'x': [1, 2, 3], 'y': [1, 4, 99]}, 1)])
def test_spearman_results(params, expected):
    response = client.get("/math/spearman", params=params)
    assert response.status_code == 200
    payload = response.json()
    assert payload["operation"] == "spearman"
    assert payload["result"] == pytest.approx(expected, rel=1e-12, abs=1e-15)


@pytest.mark.parametrize("params", [{'x': [1], 'y': [2]}, {'x': [1, 2], 'y': [1]}, {'x': [1, 1], 'y': [1, 2]}, {'x': [1, 2], 'y': [2, 'nan']}])
def test_spearman_rejects_invalid_inputs(params):
    assert client.get("/math/spearman", params=params).status_code == 422
