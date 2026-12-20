import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'actual': [1, 0], 'scores': [2, 2]}, {'points': [{'threshold': 2, 'tp': 1, 'fp': 1, 'tn': 0, 'fn': 0, 'precision': 0.5, 'recall': 1, 'false_positive_rate': 1}]}), ({'actual': [0, 1, 0], 'scores': [1, 2, 1]}, {'count': 2})])
def test_results(params, expected):
    response = client.get("/math/threshold-curve", params=params)
    assert response.status_code == 200
    data = response.json()
    for key, value in expected.items():
        if isinstance(value, float):
            assert data[key] == pytest.approx(value, rel=1e-12, abs=0)
        else:
            assert data[key] == value


@pytest.mark.parametrize("params", [{'actual': [0], 'scores': [1]}, {'actual': [0, 1], 'scores': [1]}, {'actual': [0, 1], 'scores': [1, 'inf']}])
def test_invalid(params):
    assert client.get("/math/threshold-curve", params=params).status_code == 422
