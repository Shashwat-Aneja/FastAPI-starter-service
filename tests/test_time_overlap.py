from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/time/overlap"


def test_overlap():
    params = dict(start="2026-01-01T00:00:00Z", end="2026-01-01T01:00:00Z",
                  other_start="2026-01-01T06:29:59.999999+05:30", other_end="2026-01-02T00:00:00Z")
    assert client.get(path, params=params).json()["microseconds"] == "1"
    params["other_start"] = params["end"]
    assert client.get(path, params=params).json()["start"] is None
    params["end"] = "2025-12-01T00:00:00Z"
    assert client.get(path, params=params).status_code == 422
