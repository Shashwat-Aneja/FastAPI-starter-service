import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/trimmed-mean"


@pytest.mark.parametrize("params,expected", [({'values': [2, 100, 1, 4, 3], 'proportion': 0.2}, {'result': 3, 'retained': 3}), ({'values': [1e+308, 1e+308]}, {'result': 1e+308})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': [1], 'proportion': 0.5}, {'values': [1], 'proportion': -1}, {'values': ['nan']}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
