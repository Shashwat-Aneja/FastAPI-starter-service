from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/time/calendar-days"


def test_short_day_and_reverse():
    start, end = "2024-03-10T05:00:00Z", "2024-03-11T04:00:00Z"
    for a, b, n in [(start,end,1), (end,start,-1), (end,end,0)]:
        assert client.get(path, params=dict(start=a, end=b, name="America/New_York")).json() == {"days": n}
