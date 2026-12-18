import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("actual, scores, expected", [
    ([1], [0], 1), ([1, 0, 1], [3, 2, 1], 5 / 6),
    ([1, 0, 1], [3, 3, 1], 7 / 12), ([0, 1, 1], [3, 3, 1], 7 / 12),
    ([0, 0, 1], [2, 2, 2], 1 / 3), ([0, 1], [-1e308, 1e308], 1),
])
def test_threshold_weighting(actual, scores, expected):
    response = client.get("/math/average-precision", params={"actual": actual, "scores": scores})
    assert response.status_code == 200
    assert response.json() == {"operation": "average_precision", "count": len(actual),
                               "result": pytest.approx(expected)}


@pytest.mark.parametrize("labels, scores", [([0], [1]), ([2], [0]), ([1], [1, 2]), ([1], ["nan"]), ([1], ["inf"])])
def test_invalid_inputs(labels, scores):
    response = client.get("/math/average-precision", params={"actual": labels, "scores": scores})
    assert response.status_code == 422
