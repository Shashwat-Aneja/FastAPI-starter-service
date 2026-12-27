import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/winsorize"


@pytest.mark.parametrize("params,expected", [({'values': [5, 2, 3, 1, 4], 'count': 1}, {'result': [4, 2, 3, 2, 4], 'changed': 2}), ({'values': [1, 1, 1]}, {'changed': 0}), ({'values': [2], 'count': 0}, {'result': [2]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan', 2]}, {'values': [1]}, {'values': [1, 2, 3], 'count': -1}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
