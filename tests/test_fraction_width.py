from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/time/fraction_width"


def test_fractional_widths():
    for width in range(1, 7):
        part = "123456"[:width]
        local = "1970-01-01T00:00:00." + part
        expected = part.ljust(6, "0")
        assert client.get("/time/epoch", params={"instant": local+"Z"}).json()["microseconds"] == expected
        result = client.get("/time/resolve-local", params={"name": "UTC", "local": local})
        assert result.json()["utc"].endswith("." + expected + "+00:00")
    assert client.get("/time/epoch", params={"instant": local+"7Z"}).status_code == 422
