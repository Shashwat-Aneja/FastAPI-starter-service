import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/seasonal-difference"


@pytest.mark.parametrize("params,expected", [({'values': [1, 3, 5, 1], 'lag': 2}, {'result': [4, -2]}), ({'values': [3, 2]}, {'result': [-1]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan', 2]}, {'values': [1]}, {'values': [-1e+308, 1e+308]}, {'values': [2, 3], 'lag': 0}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
