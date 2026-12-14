import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'start': '1970-01-01T00:00:00Z', 'end': '1969-12-31T23:59:59.999999Z'}, {'microseconds': -1}), ({'start': '2024-11-03T01:30:00-04:00', 'end': '2024-11-03T01:30:00-05:00'}, {'microseconds': 3600000000}), ({'start': '1970-01-01T00:00:00Z', 'end': '1970-01-01T05:30:00+05:30'}, {'microseconds': 0})])
def test_result(params, expected):
    response = client.get("/time/elapsed", params=params)
    assert response.status_code == 200
    assert response.json() == expected


@pytest.mark.parametrize("params", [{'start': '2020-01-01', 'end': '1970-01-01T00:00:00Z'}, {'start': '2020-02-30T00:00:00Z', 'end': '1970-01-01T00:00:00Z'}, {'start': '2020-01-01T00:00:00', 'end': '1970-01-01T00:00:00Z'}, {'start': '2020-01-01T00:00:00+01:60', 'end': '1970-01-01T00:00:00Z'}, {'start': '2020-01-01T00:00:00.1234567Z', 'end': '1970-01-01T00:00:00Z'}, {'start': '0001-01-01T00:00:00+01:00', 'end': '1970-01-01T00:00:00Z'}])
def test_invalid(params):
    assert client.get("/time/elapsed", params=params).status_code == 422
