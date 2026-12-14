import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


@pytest.mark.parametrize("params, expected", [({'microseconds': '-1', 'name': 'UTC'}, {'timezone': 'UTC', 'instant': '1969-12-31T23:59:59.999999+00:00'}), ({'microseconds': '0', 'name': 'Asia/Kolkata'}, {'timezone': 'Asia/Kolkata', 'instant': '1970-01-01T05:30:00+05:30'}), ({'microseconds': '253402300799999999', 'name': 'UTC'}, {'timezone': 'UTC', 'instant': '9999-12-31T23:59:59.999999+00:00'})])
def test_result(params, expected):
    response = client.get("/time/from-epoch", params=params)
    assert response.status_code == 200
    assert response.json() == expected


@pytest.mark.parametrize("params", [{'microseconds': '1.5'}, {'microseconds': '1e3'}, {'microseconds': '253402300800000000'}, {'microseconds': '-62135596800000001'}, {'microseconds': 0, 'name': 'Bad/Zone'}])
def test_invalid(params):
    assert client.get("/time/from-epoch", params=params).status_code == 422
