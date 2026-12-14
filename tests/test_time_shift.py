import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'instant': '1970-01-01T00:00:00Z', 'microseconds': -1, 'name': 'UTC'}, {'timezone': 'UTC', 'instant': '1969-12-31T23:59:59.999999+00:00'}), ({'instant': '2024-03-10T01:30:00-05:00', 'microseconds': 3600000000, 'name': 'America/New_York'}, {'timezone': 'America/New_York', 'instant': '2024-03-10T03:30:00-04:00'}), ({'instant': '2024-11-03T01:30:00-04:00', 'microseconds': 3600000000, 'name': 'America/New_York'}, {'timezone': 'America/New_York', 'instant': '2024-11-03T01:30:00-05:00'})])
def test_result(params, expected):
    response = client.get("/time/shift", params=params)
    assert response.status_code == 200
    assert response.json() == expected


@pytest.mark.parametrize("params", [{'instant': '1970-01-01T00:00:00Z', 'microseconds': '0.5'}, {'instant': '9999-12-31T23:59:59Z', 'microseconds': 1000000}, {'instant': 'yesterday', 'microseconds': 0}])
def test_invalid(params):
    assert client.get("/time/shift", params=params).status_code == 422
