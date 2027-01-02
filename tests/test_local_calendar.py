from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/time/local-calendar"


def test_iso_year_differs():
    params = dict(instant="2020-12-31T19:00:00Z", name="Asia/Kolkata")
    assert client.get(path, params=params).json() == {
        "date": "2021-01-01", "iso_year": 2020, "iso_week": 53, "iso_weekday": 5, "day_of_year": 1}
    params["name"] = "Unknown/Nowhere"
    assert client.get(path, params=params).status_code == 422
