import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'at': 0, 'x': [0, 2, 3], 'y': [1, 3, 7]}, 1), ({'at': 2, 'x': [0, 2, 3], 'y': [1, 3, 7]}, 3), ({'at': 2.5, 'x': [0, 2, 3], 'y': [1, 3, 7]}, 5), ({'at': 3, 'x': [0, 2, 3], 'y': [1, 3, 7]}, 7), ({'at': 0, 'x': [-1e+308, 1e+308], 'y': [-1e+308, 1e+308]}, 0)])
def test_interpolate_results(params, expected):
    response = client.get("/math/interpolate", params=params)
    assert response.status_code == 200
    payload = response.json()
    assert payload["operation"] == "interpolate"
    assert payload["result"] == pytest.approx(expected, rel=1e-12, abs=1e-15)


@pytest.mark.parametrize("params", [{'x': [1], 'y': [2], 'at': 1}, {'x': [1, 2], 'y': [1], 'at': 1}, {'x': [1, 1], 'y': [1, 2], 'at': 1}, {'x': [1, 2], 'y': [2, 'nan'], 'at': 1}, {'x': [0, 1], 'y': [2, 3], 'at': -1}, {'x': [0, 1], 'y': [2, 3], 'at': 2}, {'x': [0, 1], 'y': [2, 3], 'at': 'nan'}])
def test_interpolate_rejects_invalid_inputs(params):
    assert client.get("/math/interpolate", params=params).status_code == 422
