import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/interval-coverage"


@pytest.mark.parametrize("params,expected", [({'actual': [1, 3], 'lower': [1, 0], 'upper': [1, 2]}, {'coverage': 0.5, 'mean_width': 1})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'actual': [1], 'lower': [2], 'upper': [1]}, {'actual': [1], 'lower': [1], 'upper': [2, 3]}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
