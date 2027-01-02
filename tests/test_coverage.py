from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/time/coverage"


def test_union():
    times = [f"2024-01-01T0{i}:00:00Z" for i in range(4)]
    params = dict(starts=[times[1], times[0], times[2]], ends=[times[3], times[2], times[2]])
    data = client.get(path, params=params).json()
    assert data["microseconds"] == "10800000000"
    assert len(data["intervals"]) == 1
    params["ends"].pop()
    assert client.get(path, params=params).status_code == 422
