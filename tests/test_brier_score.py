import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("labels, probabilities, expected", [
    ([1, 0], [1, 0], 0), ([1, 0], [0, 1], 1), ([1, 1], [0.5, 0.5], 0.25),
    ([0, 1, 1], [0.1, 0.6, 0.9], 0.06),
])
def test_binary_scale(labels, probabilities, expected):
    response = client.get("/math/brier-score", params={"actual": labels, "probabilities": probabilities})
    assert response.status_code == 200
    assert response.json() == {"operation": "brier_score", "count": len(labels),
                               "result": pytest.approx(expected)}


@pytest.mark.parametrize("labels, probabilities", [
    ([2], [0]), ([1], [0, 1]), ([0], [-0.1]), ([0], [1.1]), ([1], ["nan"]), ([1], ["inf"]),
])
def test_invalid_inputs(labels, probabilities):
    response = client.get("/math/brier-score", params={"actual": labels, "probabilities": probabilities})
    assert response.status_code == 422
