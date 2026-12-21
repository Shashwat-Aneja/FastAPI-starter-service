import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("labels,scores,threshold,f1", [
    ("1010", [4, 3, 2, 1], 2, 0.8),
    ("10", [1, 1], 1, 2 / 3),
    ("1001", [4, 3, 2, 1], 4, 2 / 3),
])
def test_cutoff(labels, scores, threshold, f1):
    response = client.get("/math/best-f1", params={"actual": list(labels), "scores": scores})
    assert response.status_code == 200
    result = response.json()
    assert result["threshold"] == threshold
    assert result["f1"] == pytest.approx(f1)
    assert result["tp"] + result["fp"] == sum(score >= threshold for score in scores)


@pytest.mark.parametrize("labels,scores", [("11", [1, 2]), ("10", [1]), ("10", ["nan", 0])])
def test_invalid_inputs(labels, scores):
    assert client.get("/math/best-f1", params={"actual": list(labels), "scores": scores}).status_code == 422
