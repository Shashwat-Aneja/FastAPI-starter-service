import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("scores, expected", [
    ([0, 1, 2, 3], 1), ([3, 2, 1, 0], 0), ([1, 1, 1, 1], 0.5),
    ([0, 2, 1, 3], 0.75), ([-1e308, 0, 0, 1e308], 0.875),
])
def test_rank_statistic(scores, expected):
    response = client.get("/math/roc-auc", params={"actual": [0, 0, 1, 1], "scores": scores})
    assert response.status_code == 200
    assert response.json() == {"operation": "roc_auc", "count": 4, "result": expected}


@pytest.mark.parametrize("labels, scores", [
    ([1, 1], [1, 2]), ([0, 0], [1, 2]), ([0, 1], ["nan", 1]),
    ([0, 1], [1]), ([1, 2], [0, 1]), ([1, 0], [0, "inf"]),
])
def test_reject_invalid_samples(labels, scores):
    assert client.get("/math/roc-auc", params={"actual": labels, "scores": scores}).status_code == 422
