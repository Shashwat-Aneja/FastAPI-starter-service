import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/rolling-range"


@pytest.mark.parametrize("params,expected", [({'values': [2, 2, 5, 1, 3], 'window': 2}, {'minima': [2, 2, 1, 1], 'maxima': [2, 5, 5, 3]}), ({'values': [9], 'window': 1}, {'minima': [9], 'maxima': [9]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan', 2]}, {'values': [1]}, {'values': [1, 2], 'window': 0}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
