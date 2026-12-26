import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/weighted-window"


@pytest.mark.parametrize("params,expected", [({'values': [1, 4, 7], 'weights': [1, 2]}, {'result': [3, 6]}), ({'values': [1e+308, 1e+308], 'weights': [1e+308, 1e+308]}, {'result': [1e+308]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': [1], 'weights': [0]}, {'values': [1], 'weights': [1, 1]}, {'values': [1], 'weights': [-1]}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
