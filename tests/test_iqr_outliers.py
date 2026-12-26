import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/iqr-outliers"


@pytest.mark.parametrize("params,expected", [({'values': [99, 1, 2, 3, 4], 'factor': 1.5}, {'indices': [0], 'q1': 2, 'q3': 4}), ({'values': [2, 2, 2, 2]}, {'indices': []}), ({'values': [1, 2, 3, 4]}, {'q1': 1.75, 'q3': 3.25})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': ['nan', 2]}, {'values': [1]}, {'values': [1, 2, 3, 4], 'factor': -1}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422
