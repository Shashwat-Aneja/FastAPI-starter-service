import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/empirical-cdf"


@pytest.mark.parametrize("params,expected", [({'values': [2, 2, 1, 3], 'thresholds': [2, 0, 3]}, {'result': [0.75, 0, 1]}), ({'values': [1], 'thresholds': [1, 1]}, {'result': [1, 1]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan'], 'thresholds': [1]}, {'values': [1], 'thresholds': ['inf']}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
