import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'actual': [0, 1, 1], 'probabilities': [0, 0.5, 1], 'bins': 2}, {'error': 0.16666666666666666, 'bins': [{'index': 0, 'count': 1, 'mean': 0, 'rate': 0}, {'index': 1, 'count': 2, 'mean': 0.75, 'rate': 1}]}), ({'actual': [0, 1], 'probabilities': [0, 1]}, {'error': 0})])
def test_results(params, expected):
    response = client.get("/math/calibration", params=params)
    assert response.status_code == 200
    data = response.json()
    for key, value in expected.items():
        if isinstance(value, float):
            assert data[key] == pytest.approx(value, rel=1e-12, abs=0)
        else:
            assert data[key] == value


@pytest.mark.parametrize("params", [{'actual': [1], 'probabilities': [1, 0]}, {'actual': [2], 'probabilities': [0]}, {'actual': [0], 'probabilities': ['nan']}, {'actual': [1], 'probabilities': [1.1]}, {'actual': [0], 'probabilities': [-0.1]}, {'actual': [0], 'probabilities': [0], 'bins': 0}, {'actual': [0], 'probabilities': [0], 'bins': 101}])
def test_invalid(params):
    assert client.get("/math/calibration", params=params).status_code == 422
