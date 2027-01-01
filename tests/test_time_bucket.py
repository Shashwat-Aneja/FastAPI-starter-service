from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/time/bucket"


def test_negative_and_boundary():
    params = dict(instant="1969-12-31T23:59:59.999999Z", seconds=60)
    data = client.get(path, params=params).json()
    assert data["start"] == "1969-12-31T23:59:00+00:00"
    params["instant"] = data["end"]
    assert client.get(path, params=params).json()["start"] == data["end"]
    params["seconds"] = 0
    assert client.get(path, params=params).status_code == 422


def test_overflow():
    assert client.get(path, params=dict(instant="9999-12-31T23:59:59Z", seconds=60)).status_code == 422
