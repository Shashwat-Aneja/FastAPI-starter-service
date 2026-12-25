import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/autocorrelation"


@pytest.mark.parametrize("params,expected", [({'values': [1, 2, 1, 2], 'lag': 1}, {'result': -0.75, 'pairs': 3}), ({'values': [1e+308, -1e+308], 'lag': 0}, {'result': 1})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan', 2]}, {'values': [1]}, {'values': [1, 1]}, {'values': [1, 2], 'lag': -1}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
