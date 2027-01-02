from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/time/shift-months"


def test_month_ends():
    for day, months, result in [("2024-01-31",1,"2024-02-29"), ("2024-02-29",-12,"2023-02-28")]:
        assert client.get(path, params=dict(day=day, months=months)).json() == {"date":result}
    assert client.get(path, params=dict(day="0001-01-01", months=-1)).status_code == 422
