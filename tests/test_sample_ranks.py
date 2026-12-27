import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/sample-ranks"


@pytest.mark.parametrize("params,expected", [({'values': [4, 1, 1], 'ties': 'dense'}, {'result': [2, 1, 1]}), ({'values': [4, 1, 1], 'ties': 'competition'}, {'result': [3, 1, 1]}), ({'values': [4, 1, 1]}, {'result': [3, 1.5, 1.5]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': [1], 'ties': 'other'}, {'values': ['inf']}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
