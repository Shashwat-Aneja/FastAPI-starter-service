import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/local-peaks"


@pytest.mark.parametrize("params,expected", [({'values': [1, 3, 3, 0, 2, 1], 'min_rise': 2}, {'indices': [1]}), ({'values': [2, 2, 1, 2, 2]}, {'indices': []}), ({'values': [1, 3, 3, 3, 1]}, {'indices': [2]})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan', 2]}, {'values': [1]}, {'values': [1, 2, 3], 'min_rise': -1}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
