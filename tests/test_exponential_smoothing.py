import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/exponential-smoothing"


@pytest.mark.parametrize("params,expected", [({'values': [1, 3, 6], 'alpha': 0.5}, {'result': [1, 2, 4], 'forecast': 4}), ({'values': [1e+308, -1e+308]}, {'forecast': 0})])
def test_metric(params, expected):
    response = client.get(path, params=params)
    assert response.status_code == 200
    for key, value in expected.items():
        assert response.json()[key] == pytest.approx(value)


@pytest.mark.parametrize("params", [{'values': [1], 'alpha': 0}, {'values': ['inf']}, {'values': [1], 'alpha': 2}])
def test_rejected(params):
    assert client.get(path, params=params).status_code == 422


def test_smoothing_retains_sub_ulp_state_between_samples():
    higher = 1 + 2**-52
    response = client.get(path, params={'values': [1, higher, higher, higher], 'alpha': .5})
    assert response.status_code == 200
    assert response.json()['result'] == [1, 1, higher, higher]
