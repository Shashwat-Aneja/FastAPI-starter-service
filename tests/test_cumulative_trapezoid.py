import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/cumulative-trapezoid"


@pytest.mark.parametrize("params,expected", [({'values': [0, 2, 0], 'spacing': 0.5}, {'result': [0, 0.5, 1]}), ({'values': [1e+308, 1e+308]}, {'result': [0, 1e+308]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan', 2]}, {'values': [1]}, {'values': [1, 2], 'spacing': 0}, {'values': [1e+308, 1e+308], 'spacing': 3}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
