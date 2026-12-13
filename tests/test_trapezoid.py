import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'x': [0, 1, 3], 'y': [0, 2, 2]}, 5), ({'x': [-1e+308, 1e+308], 'y': [-1e+308, 1e+308]}, 0), ({'x': [0, 1], 'y': [-3, -1]}, -2)])
def test_trapezoid_results(params, expected):
    response = client.get("/math/trapezoid", params=params)
    assert response.status_code == 200
    payload = response.json()
    assert payload["operation"] == "trapezoid"
    assert payload["result"] == pytest.approx(expected, rel=1e-12, abs=1e-15)


@pytest.mark.parametrize("params", [{'x': [1], 'y': [2]}, {'x': [1, 2], 'y': [1]}, {'x': [1, 1], 'y': [1, 2]}, {'x': [1, 2], 'y': [2, 'nan']}, {'x': [0, 1e+308], 'y': [2, 3]}, {'x': [2, 1], 'y': [2, 3]}])
def test_trapezoid_rejects_invalid_inputs(params):
    assert client.get("/math/trapezoid", params=params).status_code == 422
