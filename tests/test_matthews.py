import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'actual': [0, 1], 'predicted': [1, 0]}, {'result': -1}), ({'actual': [0, 1], 'predicted': [0, 1]}, {'result': 1}), ({'actual': [1, 1, 0], 'predicted': [1, 0, 0]}, {'result': 0.5})])
def test_results(params, expected):
    response = client.get("/math/matthews", params=params)
    assert response.status_code == 200
    data = response.json()
    for key, value in expected.items():
        if isinstance(value, float):
            assert data[key] == pytest.approx(value, rel=1e-12, abs=0)
        else:
            assert data[key] == value


@pytest.mark.parametrize("params", [{'actual': [1], 'predicted': [1]}, {'actual': [0, 1], 'predicted': [1]}, {'actual': [0, 1], 'predicted': [1, 1]}, {'actual': [0, 1], 'predicted': [2, 1]}])
def test_invalid(params):
    assert client.get("/math/matthews", params=params).status_code == 422
