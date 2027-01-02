from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/time/zone-info"


def test_fall_back():
    for hour, fold, offset in [(5, 0, -14400), (6, 1, -18000)]:
        data = client.get(path, params={"instant": f"2024-11-03T0{hour}:30:00Z",
                                        "name": "America/New_York"}).json()
        assert data["fold"] == fold
        assert data["offset_seconds"] == offset
        assert data["dst_seconds"] == (1-fold)*3600
