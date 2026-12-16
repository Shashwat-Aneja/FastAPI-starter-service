import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def metrics(actual, predicted):
    return client.get("/math/binary-metrics", params={"actual": actual, "predicted": predicted})


def test_confusion_counts_with_asymmetric_errors():
    response = metrics([1, 0, 1, 0, 0], [1, 1, 0, 1, 0])
    assert response.status_code == 200
    assert response.json() == {
        "operation": "binary_metrics", "count": 5, "tp": 1, "fp": 2, "tn": 1, "fn": 1,
        "accuracy": 0.4, "precision": 1 / 3, "recall": 0.5, "f1": 0.4,
    }


def test_undefined_metrics_are_distinct_from_zero():
    result = metrics([0], [0]).json()
    assert result["precision"] is result["recall"] is result["f1"] is None
    assert metrics([1], [0]).json()["f1"] == 0


@pytest.mark.parametrize("actual, predicted", [([1], [1, 0]), ([2], [0]), ([1], ["0.1"]), ([0], ["yes"])])
def test_invalid_label_pairs(actual, predicted):
    assert metrics(actual, predicted).status_code == 422
