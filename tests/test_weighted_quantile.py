import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/weighted-quantile"


@pytest.mark.parametrize("params,expected", [({'values': [8, 2, 1], 'weights': [4, 1, 0], 'q': 0.5}, {'result': 8}), ({'values': [1, 2], 'weights': [0, 3], 'q': 0}, {'result': 2}), ({'values': [2, 4], 'weights': [1e+308, 1e+308], 'q': 1}, {'result': 4})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': [1], 'weights': [0]}, {'values': [1], 'weights': [-1]}, {'values': [1], 'weights': [1, 2]}, {'values': [1], 'weights': [1], 'q': 2}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422


@pytest.mark.parametrize("weights,q,expected", [
    ([1] * 10, "0.1", 1),
    ([0.1, 0.2, 0.7], "0.3", 2),
    ([1] * 10, "0.10000000000000002", 2),
])
def test_decimal_quantile_boundary(weights, q, expected):
    response = client.get(path, params={"values": list(range(1, len(weights)+1)),
                                        "weights": weights, "q": q})
    assert response.status_code == 200
    assert response.json()["result"] == expected
