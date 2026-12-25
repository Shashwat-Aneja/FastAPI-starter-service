import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/rolling-center"


@pytest.mark.parametrize("params,expected", [({'values': [1, 1, 7, 4], 'window': 3}, {'means': [3, 4], 'medians': [1, 4]}), ({'values': [1e+308, 1e+308]}, {'means': [1e+308], 'medians': [1e+308]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan', 2]}, {'values': [1]}, {'values': [1, 2], 'window': 0}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
