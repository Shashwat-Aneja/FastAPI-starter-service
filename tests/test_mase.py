import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/mase"


@pytest.mark.parametrize("params,expected", [({'actual': [2, 4], 'predicted': [1, 6], 'history': [1, 8, 4], 'lag': 2}, {'result': 0.5}), ({'actual': [0], 'predicted': [0], 'history': [1, 2]}, {'result': 0})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'actual': [2, 4], 'predicted': [1, 6], 'history': [1, 1]}, {'actual': [2, 4], 'predicted': [1, 6], 'history': [1], 'lag': 1}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
