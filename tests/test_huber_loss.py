import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/huber-loss"


@pytest.mark.parametrize("params,expected", [({'actual': [2, 4], 'predicted': [1, 6], 'delta': 1}, {'result': 1}), ({'actual': [2, 4], 'predicted': [1, 6], 'delta': 2}, {'result': 1.25})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'actual': [1], 'predicted': [1, 2]}, {'actual': ['nan'], 'predicted': [1]}, {'actual': [2, 4], 'predicted': [1, 6], 'delta': 0}, {'actual': [1e+308], 'predicted': [-1e+308]}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
