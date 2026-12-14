import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'instant': '1970-01-01T00:00:00Z'}, {'microseconds': '0'}), ({'instant': '1969-12-31T23:59:59.999999Z'}, {'microseconds': '-1'}), ({'instant': '1970-01-01T05:30:00.000001+05:30'}, {'microseconds': '1'}), ({'instant': '9999-12-31T23:59:59.999999Z'}, {'microseconds': '253402300799999999'})])
def test_result(params, expected):
    response = client.get("/time/epoch", params=params)
    assert response.status_code == 200
    assert response.json() == expected


@pytest.mark.parametrize("params", [{'instant': '2020-01-01'}, {'instant': '2020-02-30T00:00:00Z'}, {'instant': '2020-01-01T00:00:00'}, {'instant': '2020-01-01T00:00:00+01:60'}, {'instant': '2020-01-01T00:00:00.1234567Z'}, {'instant': '0001-01-01T00:00:00+01:00'}])
def test_invalid(params):
    assert client.get("/time/epoch", params=params).status_code == 422
