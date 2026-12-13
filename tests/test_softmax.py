import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'values': [1000, 1000]}, [0.5, 0.5]), ({'values': [-1e+308, 1e+308]}, [0, 1]), ({'values': [-1, 0]}, [0.2689414213699951, 0.7310585786300049])])
def test_softmax_results(params, expected):
    response = client.get("/math/softmax", params=params)
    assert response.status_code == 200
    payload = response.json()
    assert payload["operation"] == "softmax"
    assert payload["result"] == pytest.approx(expected, rel=1e-12, abs=1e-15)


@pytest.mark.parametrize("params", [{}, {'values': ['inf']}, {'values': ['nan', 0]}])
def test_softmax_rejects_invalid_inputs(params):
    assert client.get("/math/softmax", params=params).status_code == 422
