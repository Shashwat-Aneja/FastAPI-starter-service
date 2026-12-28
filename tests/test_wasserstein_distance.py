import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
path = "/math/wasserstein-distance"


@pytest.mark.parametrize("left,right,expected", [
    ([0, 0, 2], [1, 2], 0.8333333333333334),
    ([1, 2], [2, 0, 0], 0.8333333333333334),
    ([3, 3], [3], 0),
    ([4, 3], [3, 4], 0),
])
def test_distance(left, right, expected):
    response = client.get(path, params={"left": left, "right": right})
    assert response.status_code == 200
    assert response.json()["result"] == pytest.approx(expected)


@pytest.mark.parametrize("invalid", ["inf", "-inf", "nan"])
def test_invalid(invalid):
    assert client.get(path, params={"left": 1, "right": invalid}).status_code == 422
