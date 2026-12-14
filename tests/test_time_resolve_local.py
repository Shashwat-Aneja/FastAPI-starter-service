import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'local': '2024-11-03T01:30:00', 'name': 'America/New_York', 'fold': 0}, {'utc': '2024-11-03T05:30:00+00:00'}), ({'local': '2024-11-03T01:30:00', 'name': 'America/New_York', 'fold': 1}, {'utc': '2024-11-03T06:30:00+00:00'}), ({'local': '1970-01-01T05:30:00', 'name': 'Asia/Kolkata'}, {'utc': '1970-01-01T00:00:00+00:00'})])
def test_result(params, expected):
    response = client.get("/time/resolve-local", params=params)
    assert response.status_code == 200
    assert response.json() == expected


@pytest.mark.parametrize("params", [{'local': '2024-11-03T01:30:00', 'name': 'America/New_York'}, {'local': '2024-03-10T02:30:00', 'name': 'America/New_York'}, {'local': '2024-11-03T01:30:00', 'name': 'UTC', 'fold': 1}, {'local': '2024-11-03T01:30:00', 'name': 'America/New_York', 'fold': 2}, {'local': '1970-01-01T00:00:00Z', 'name': 'UTC'}, {'local': '2024-11-03T01:30:00', 'name': 'Unknown/Zone'}])
def test_invalid(params):
    assert client.get("/time/resolve-local", params=params).status_code == 422
