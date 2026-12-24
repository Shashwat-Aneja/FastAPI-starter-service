import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/concordance"


@pytest.mark.parametrize("params,expected", [({'actual': [1, 2], 'predicted': [2, 3]}, {'result': 0.3333333333333333}), ({'actual': [1, 2], 'predicted': [2, 1]}, {'result': -1}), ({'actual': [1e+308, 0], 'predicted': [1e+308, 0]}, {'result': 1})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'actual': [1], 'predicted': [1, 2]}, {'actual': ['nan'], 'predicted': [1]}, {'actual': [0], 'predicted': [0]}, {'actual': [1, 1], 'predicted': [1, 1]}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
