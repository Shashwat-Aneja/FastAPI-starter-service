import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/interval-score"


@pytest.mark.parametrize("params,expected", [({'actual': [0, 2, 4], 'lower': [1, 1, 1], 'upper': [3, 3, 3], 'alpha': 0.5}, {'result': 4.666666666666667}), ({'actual': [1], 'lower': [1], 'upper': [1]}, {'result': 0})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'actual': [1], 'lower': [2], 'upper': [1]}, {'actual': [1], 'lower': [1], 'upper': [2], 'alpha': 0}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
