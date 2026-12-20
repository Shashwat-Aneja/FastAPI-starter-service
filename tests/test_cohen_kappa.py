import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'left': ['a', 'b', 'c'], 'right': ['a', 'b', 'c']}, {'result': 1}), ({'left': ['a', 'b', 'c'], 'right': ['b', 'c', 'a']}, {'result': -0.5}), ({'left': ['a', 'a', 'b'], 'right': ['a', 'b', 'b']}, {'result': 0.4})])
def test_results(params, expected):
    response = client.get("/math/cohen-kappa", params=params)
    assert response.status_code == 200
    data = response.json()
    for key, value in expected.items():
        if isinstance(value, float):
            assert data[key] == pytest.approx(value, rel=1e-12, abs=0)
        else:
            assert data[key] == value


@pytest.mark.parametrize("params", [{'left': ['a'], 'right': ['a']}, {'left': [' '], 'right': ['b']}, {'left': ['a', 'b'], 'right': ['b']}])
def test_invalid(params):
    assert client.get("/math/cohen-kappa", params=params).status_code == 422
