import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'actual': [0, 1], 'probabilities': [0, 1]}, {'result': 0}), ({'actual': [0], 'probabilities': [1e-30]}, {'result': 1e-30}), ({'actual': [1, 0], 'probabilities': [0.5, 0.5]}, {'result': 0.6931471805599453})])
def test_results(params, expected):
    response = client.get("/math/log-loss", params=params)
    assert response.status_code == 200
    data = response.json()
    for key, value in expected.items():
        if isinstance(value, float):
            assert data[key] == pytest.approx(value, rel=1e-12, abs=0)
        else:
            assert data[key] == value


@pytest.mark.parametrize("params", [{'actual': [1], 'probabilities': [1, 0]}, {'actual': [2], 'probabilities': [0]}, {'actual': [0], 'probabilities': ['nan']}, {'actual': [1], 'probabilities': [1.1]}, {'actual': [0], 'probabilities': [-0.1]}, {'actual': [1], 'probabilities': [0]}, {'actual': [0], 'probabilities': [1]}])
def test_invalid(params):
    assert client.get("/math/log-loss", params=params).status_code == 422
