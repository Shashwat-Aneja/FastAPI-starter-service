import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/percentage-errors"


@pytest.mark.parametrize("params,expected", [({'actual': [2, 4], 'predicted': [1, 6]}, {'wape': 50, 'smape': 53.333333333333336}), ({'actual': [0], 'predicted': [0]}, {'smape': 0, 'wape': None}), ({'actual': [1e+308], 'predicted': [-1e+308]}, {'smape': 200, 'wape': 200})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'actual': [1], 'predicted': [1, 2]}, {'actual': ['nan'], 'predicted': [1]}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
