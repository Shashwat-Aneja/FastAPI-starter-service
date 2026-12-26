import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/run-lengths"


@pytest.mark.parametrize("params,expected", [({'values': [1, 1, 2, 1, 1]}, {'starts': [0, 2, 3], 'lengths': [2, 1, 2], 'levels': [1, 2, 1]}), ({'values': [-0.0, 0.0]}, {'lengths': [2]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan']}, {'values': ['inf']}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
