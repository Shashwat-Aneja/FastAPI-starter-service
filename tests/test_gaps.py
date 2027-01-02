from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/time/gaps"


def test_clipping_and_gap():
    a,b,c,d,e,f = [f"2024-01-01T0{i}:00:00Z" for i in range(6)]
    params = dict(start=b, end=e, starts=[a,d], ends=[c,f])
    data = client.get(path, params=params).json()
    assert data["microseconds"] == "3600000000"
    assert len(data["intervals"]) == 1
    params.update(starts=[a], ends=[f])
    assert client.get(path, params=params).json()["intervals"] == []
    params.update(start=e,end=b)
    assert client.get(path, params=params).status_code == 422
