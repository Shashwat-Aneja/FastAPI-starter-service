import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/max-drawdown"


@pytest.mark.parametrize("params,expected", [({'values': [4, 2, 10, 3]}, {'result': 0.7, 'peak': 2, 'trough': 3}), ({'values': [1, 2]}, {'result': 0, 'peak': 0, 'trough': 0})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': [1, 0]}, {'values': [-1]}, {'values': ['nan']}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
