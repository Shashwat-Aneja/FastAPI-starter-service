import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/histogram"


@pytest.mark.parametrize("params,expected", [({'values': [-1, 0, 1, 2, 3], 'edges': [0, 1, 2]}, {'counts': [1, 2], 'underflow': 1, 'overflow': 1}), ({'values': [0, 1], 'edges': [0, 1]}, {'counts': [2]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': [1], 'edges': [1]}, {'values': [1], 'edges': [0, 0]}, {'values': [1], 'edges': [3, 1]}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
