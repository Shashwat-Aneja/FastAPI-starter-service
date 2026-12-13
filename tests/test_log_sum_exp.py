import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'values': [1000, 1000]}, 1000.6931471805599), ({'values': [-1000, -1000]}, -999.3068528194401), ({'values': [-1e+308, 1e+308]}, 1e+308), ({'values': [-7]}, -7)])
def test_log_sum_exp_results(params, expected):
    response = client.get("/math/log-sum-exp", params=params)
    assert response.status_code == 200
    payload = response.json()
    assert payload["operation"] == "log_sum_exp"
    assert payload["result"] == pytest.approx(expected, rel=1e-12, abs=1e-15)


@pytest.mark.parametrize("params", [{}, {'values': ['inf']}, {'values': ['nan', 0]}])
def test_log_sum_exp_rejects_invalid_inputs(params):
    assert client.get("/math/log-sum-exp", params=params).status_code == 422
