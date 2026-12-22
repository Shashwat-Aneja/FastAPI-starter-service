import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/directional-accuracy"


@pytest.mark.parametrize("params,expected", [({'actual': [1, 1, 2, 1], 'predicted': [2, 2, 1, 0]}, {'result': 0.6666666666666666, 'comparisons': 3}), ({'actual': [2, 4], 'predicted': [1, 6]}, {'result': 1})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'actual': [1], 'predicted': [1, 2]}, {'actual': ['nan'], 'predicted': [1]}, {'actual': [0], 'predicted': [0]}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
