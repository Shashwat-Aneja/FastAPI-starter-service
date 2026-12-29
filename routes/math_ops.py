import math
import sys
from fractions import Fraction

from fastapi import APIRouter, HTTPException, Query
from typing import List

router = APIRouter(
    prefix="/math",
    tags=["Math Operations"],
)


def _validate_operands(x: float, y: float) -> None:
    if not math.isfinite(x) or not math.isfinite(y):
        raise HTTPException(status_code=422, detail="Operands must be finite numbers.")


def _finite_result(result: float) -> float:
    if not math.isfinite(result):
        raise HTTPException(status_code=422, detail="Result is outside the supported numeric range.")
    return result


@router.get("/add")
def add(x: float, y: float):
    _validate_operands(x, y)
    result = _finite_result(x + y)
    return {"operation": "add", "x": x, "y": y, "result": result}


@router.get("/subtract")
def subtract(x: float, y: float):
    _validate_operands(x, y)
    result = _finite_result(x - y)
    return {"operation": "subtract", "x": x, "y": y, "result": result}


@router.get("/multiply")
def multiply(x: float, y: float):
    _validate_operands(x, y)
    result = _finite_result(x * y)
    return {"operation": "multiply", "x": x, "y": y, "result": result}


@router.get("/divide")
def divide(x: float, y: float):
    _validate_operands(x, y)
    if y == 0:
        raise HTTPException(status_code=400, detail="Cannot divide by zero.")
    result = _finite_result(x / y)
    return {"operation": "divide", "x": x, "y": y, "result": result}


@router.get("/modulo")
def modulo(x: float, y: float):
    _validate_operands(x, y)
    if y == 0:
        raise HTTPException(status_code=400, detail="Cannot take modulo by zero.")
    result = _finite_result(x % y)
    return {"operation": "modulo", "x": x, "y": y, "result": result}


@router.get("/power")
def power(x: float, y: float):
    """Raise a finite base to a finite exponent within real-number bounds."""
    _validate_operands(x, y)
    try:
        result = math.pow(x, y)
    except (ValueError, OverflowError):
        raise HTTPException(status_code=422, detail="Power is undefined or outside the supported numeric range.")
    return {"operation": "power", "x": x, "y": y, "result": _finite_result(result)}


@router.get("/statistics")
def statistics(values: List[float] = Query(...)):
    """Summarize 1–1000 finite values without overflowing a representable mean."""
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(value) for value in values):
        raise HTTPException(status_code=422, detail="Provide 1–1000 finite numeric values.")
    try:
        mean = math.fsum(values) / len(values)
    except OverflowError:
        total = sum((Fraction.from_float(value) for value in values), Fraction())
        mean = float(total / len(values))
    return {"operation": "statistics", "count": len(values), "minimum": min(values), "maximum": max(values), "mean": _finite_result(mean)}


@router.get("/hypot")
def hypot(values: List[float] = Query(...)):
    """Compute a stable Euclidean norm over 1–1000 finite coordinates."""
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(value) for value in values):
        raise HTTPException(status_code=422, detail="Provide 1–1000 finite numeric values.")
    return {"operation": "hypot", "count": len(values), "result": _finite_result(math.hypot(*values))}


@router.get("/normalize")
def normalize(values: List[float] = Query(...)):
    """Normalize a nonzero finite vector without overflowing its magnitude."""
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(value) for value in values):
        raise HTTPException(status_code=422, detail="Provide 1–1000 finite numeric values.")
    scale = max(abs(value) for value in values)
    if scale == 0:
        raise HTTPException(status_code=422, detail="A zero vector cannot be normalized.")
    scaled = [value / scale for value in values]
    length = math.hypot(*scaled)
    return {"operation": "normalize", "count": len(values), "unit_vector": [value / length for value in scaled]}


@router.get("/quantile")
def quantile(q: float, values: List[float] = Query(...)):
    """Linearly interpolate a bounded finite sample at q in [0, 1]."""
    if not math.isfinite(q) or not 0 <= q <= 1 or not 1 <= len(values) <= 1000 or any(not math.isfinite(value) for value in values):
        raise HTTPException(status_code=422, detail="Provide q from 0 to 1 and 1–1000 finite values.")
    ordered = sorted(values)
    position = Fraction.from_float(q) * (len(ordered) - 1)
    lower = position.numerator // position.denominator
    weight = position - lower
    upper = min(lower + 1, len(ordered) - 1)
    result = float(Fraction.from_float(ordered[lower]) * (1 - weight) + Fraction.from_float(ordered[upper]) * weight)
    return {"operation": "quantile", "q": q, "count": len(values), "method": "linear", "result": _finite_result(result)}


@router.get("/dot")
def dot(x: List[float] = Query(...), y: List[float] = Query(...)):
    if not 1 <= len(x) <= 1000 or len(x) != len(y) or any(not math.isfinite(v) for v in x + y):
        raise HTTPException(status_code=422, detail="Provide equally sized vectors of 1–1000 finite coordinates.")
    try:
        products = [a * b for a, b in zip(x, y)]
        if any((product == 0 and a != 0 and b != 0) or 0 < abs(product) < sys.float_info.min for product, a, b in zip(products, x, y)):
            raise OverflowError
        result = math.fsum(products)
        if not math.isfinite(result):
            raise OverflowError
    except (ValueError, OverflowError):
        exact = sum((Fraction.from_float(a) * Fraction.from_float(b) for a, b in zip(x, y)), Fraction())
        try:
            result = float(exact)
        except OverflowError:
            raise HTTPException(status_code=422, detail="Dot product is outside the supported numeric range.")
    return {"operation": "dot", "count": len(x), "result": _finite_result(result)}


@router.get("/weighted-mean")
def weighted_mean(values: List[float] = Query(...), weights: List[float] = Query(...)):
    if not 1 <= len(values) <= 1000 or len(values) != len(weights) or any(not math.isfinite(v) for v in values + weights) or any(w < 0 for w in weights) or not any(w > 0 for w in weights):
        raise HTTPException(status_code=422, detail="Provide 1–1000 finite values and matching non-negative weights with a positive total.")
    exact_weights = [Fraction.from_float(w) for w in weights]
    total = sum(exact_weights, Fraction())
    numerator = sum((Fraction.from_float(v) * w for v, w in zip(values, exact_weights)), Fraction())
    return {"operation": "weighted_mean", "count": len(values), "result": _finite_result(float(numerator / total))}


@router.get("/median-absolute-deviation")
def median_absolute_deviation(values: List[float] = Query(...)):
    """Return the unscaled robust spread of a bounded finite sample."""
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(value) for value in values):
        raise HTTPException(status_code=422, detail="Provide 1–1000 finite numeric values.")
    def median(ordered):
        middle = len(ordered) // 2
        return ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2
    exact = sorted(Fraction.from_float(value) for value in values)
    center = median(exact)
    deviation = median(sorted(abs(value - center) for value in exact))
    try:
        result = float(deviation)
    except OverflowError:
        raise HTTPException(status_code=422, detail="Deviation is outside the supported numeric range.")
    return {"operation": "median_absolute_deviation", "count": len(values), "median": float(center), "result": _finite_result(result), "scaled": False}


@router.get("/cosine-similarity")
def cosine_similarity(x: List[float] = Query(...), y: List[float] = Query(...)):
    if not 1 <= len(x) <= 1000 or len(x) != len(y) or any(not math.isfinite(v) for v in x + y):
        raise HTTPException(status_code=422, detail="Provide equally sized vectors of 1–1000 finite coordinates.")
    scale_x, scale_y = max(map(abs, x)), max(map(abs, y))
    if not scale_x or not scale_y:
        raise HTTPException(status_code=422, detail="Cosine similarity requires nonzero vectors.")
    a, b = [v / scale_x for v in x], [v / scale_y for v in y]
    result = math.fsum(u * v for u, v in zip(a, b)) / math.hypot(*a) / math.hypot(*b)
    return {"operation": "cosine_similarity", "count": len(x), "result": max(-1.0, min(1.0, result))}


@router.get("/root-mean-square")
def root_mean_square(values: List[float] = Query(...)):
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(v) for v in values):
        raise HTTPException(status_code=422, detail="Provide 1–1000 finite numeric values.")
    scale = max(map(abs, values))
    result = scale * math.sqrt(math.fsum((v / scale) ** 2 for v in values) / len(values)) if scale else 0.0
    return {"operation": "root_mean_square", "count": len(values), "result": _finite_result(result)}


@router.get("/geometric-mean")
def geometric_mean(values: List[float] = Query(...)):
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(v) or v <= 0 for v in values):
        raise HTTPException(status_code=422, detail="Provide 1–1000 positive finite values.")
    logarithmic_mean = math.fsum(math.log(v) for v in values) / len(values)
    try:
        result = math.exp(logarithmic_mean)
    except OverflowError:
        # A positive geometric mean cannot exceed the largest input.
        result = max(values)
    result = min(max(values), max(min(values), result))
    return {"operation": "geometric_mean", "count": len(values), "result": _finite_result(result)}


@router.get("/harmonic-mean")
def harmonic_mean(values: List[float] = Query(...)):
    """Average positive rates without reciprocal overflow or underflow."""
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(v) or v <= 0 for v in values):
        raise HTTPException(status_code=422, detail="Provide 1–1000 positive finite values.")
    reciprocal_sum = sum((1 / Fraction.from_float(v) for v in values), Fraction())
    result = float(Fraction(len(values)) / reciprocal_sum)
    return {"operation": "harmonic_mean", "count": len(values), "result": _finite_result(result)}


@router.get("/variance")
def variance(values: List[float] = Query(...), sample: bool = False):
    """Return population variance, or the unbiased sample estimate, exactly centered."""
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(v) for v in values) or (sample and len(values) < 2):
        raise HTTPException(status_code=422, detail="Provide 1–1000 finite values; sample variance requires at least two.")
    exact = [Fraction.from_float(v) for v in values]
    center = sum(exact, Fraction()) / len(exact)
    divisor = len(exact) - int(sample)
    squared = sum(((v - center) ** 2 for v in exact), Fraction()) / divisor
    try:
        result = float(squared)
    except OverflowError:
        raise HTTPException(status_code=422, detail="Variance is outside the supported numeric range.")
    return {"operation": "variance", "count": len(values), "sample": sample, "mean": float(center), "result": _finite_result(result)}


@router.get("/standard-deviation")
def standard_deviation(values: List[float] = Query(...), sample: bool = False):
    """Compute centered spread even when its intermediate variance cannot fit."""
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(v) for v in values) or (sample and len(values) < 2):
        raise HTTPException(status_code=422, detail="Provide 1–1000 finite values; sample spread requires at least two.")
    exact = [Fraction.from_float(v) for v in values]
    center = sum(exact, Fraction()) / len(exact)
    deviations = [abs(v - center) for v in exact]
    scale = max(deviations)
    divisor = len(exact) - int(sample)
    normalized = math.sqrt(math.fsum(float(v / scale) ** 2 for v in deviations) / divisor) if scale else 0.0
    try:
        result = float(scale * Fraction.from_float(normalized))
    except OverflowError:
        raise HTTPException(status_code=422, detail="Standard deviation is outside the supported numeric range.")
    return {"operation": "standard_deviation", "count": len(values), "sample": sample, "mean": float(center), "result": _finite_result(result)}


@router.get("/covariance")
def covariance(x: List[float] = Query(...), y: List[float] = Query(...), sample: bool = False):
    """Compute bounded paired covariance with exact centering/products."""
    if not 1 <= len(x) <= 1000 or len(x) != len(y) or any(not math.isfinite(v) for v in x + y) or (sample and len(x) < 2):
        raise HTTPException(status_code=422, detail="Provide matching vectors of 1–1000 finite values; sample covariance requires two.")
    a, b = [Fraction.from_float(v) for v in x], [Fraction.from_float(v) for v in y]
    center_a, center_b = sum(a, Fraction()) / len(a), sum(b, Fraction()) / len(b)
    exact = sum(((u - center_a) * (v - center_b) for u, v in zip(a, b)), Fraction()) / (len(a) - int(sample))
    try:
        result = float(exact)
    except OverflowError:
        raise HTTPException(status_code=422, detail="Covariance is outside the supported numeric range.")
    return {"operation": "covariance", "count": len(a), "sample": sample, "x_mean": float(center_a), "y_mean": float(center_b), "result": _finite_result(result)}


@router.get("/correlation")
def correlation(x: List[float] = Query(...), y: List[float] = Query(...)):
    """Compute bounded Pearson correlation without overflowing centered scales."""
    if not 2 <= len(x) <= 1000 or len(x) != len(y) or any(not math.isfinite(v) for v in x + y):
        raise HTTPException(status_code=422, detail="Provide aligned vectors of 2–1000 finite values.")
    a, b = [Fraction.from_float(v) for v in x], [Fraction.from_float(v) for v in y]
    center_a, center_b = sum(a, Fraction()) / len(a), sum(b, Fraction()) / len(b)
    a, b = [v - center_a for v in a], [v - center_b for v in b]
    scale_a, scale_b = max(map(abs, a)), max(map(abs, b))
    if not scale_a or not scale_b:
        raise HTTPException(status_code=422, detail="Correlation requires nonconstant vectors.")
    a, b = [float(v / scale_a) for v in a], [float(v / scale_b) for v in b]
    result = math.fsum(u * v for u, v in zip(a, b)) / math.hypot(*a) / math.hypot(*b)
    return {"operation": "correlation", "count": len(a), "result": max(-1.0, min(1.0, result))}


@router.get("/error-metrics")
def error_metrics(actual: List[float] = Query(...), predicted: List[float] = Query(...)):
    """Measure paired prediction errors without intermediate range overflow."""
    if not 1 <= len(actual) <= 1000 or len(actual) != len(predicted) or any(not math.isfinite(v) for v in actual + predicted):
        raise HTTPException(status_code=422, detail="Provide aligned actual/predicted vectors of 1–1000 finite values.")
    errors = [abs(Fraction.from_float(a) - Fraction.from_float(p)) for a, p in zip(actual, predicted)]
    scale = max(errors)
    normalized_rms = math.sqrt(math.fsum(float(e / scale) ** 2 for e in errors) / len(errors)) if scale else 0.0
    try:
        mae = float(sum(errors, Fraction()) / len(errors))
        rmse = float(scale * Fraction.from_float(normalized_rms))
    except OverflowError:
        raise HTTPException(status_code=422, detail="Prediction error metrics are outside the supported numeric range.")
    return {"operation": "error_metrics", "count": len(errors), "mae": _finite_result(mae), "rmse": _finite_result(rmse)}


@router.get("/r2-score")
def r2_score(actual: List[float] = Query(...), predicted: List[float] = Query(...)):
    """Evaluate prediction quality against the actual-value mean baseline."""
    if not 2 <= len(actual) <= 1000 or len(actual) != len(predicted) or any(not math.isfinite(v) for v in actual + predicted):
        raise HTTPException(status_code=422, detail="Provide aligned actual/predicted vectors of 2–1000 finite values.")
    a, p = [Fraction.from_float(v) for v in actual], [Fraction.from_float(v) for v in predicted]
    center = sum(a, Fraction()) / len(a)
    total = sum(((v - center) ** 2 for v in a), Fraction())
    if not total:
        raise HTTPException(status_code=422, detail="R-squared requires nonconstant actual values.")
    residual = sum(((v - estimate) ** 2 for v, estimate in zip(a, p)), Fraction())
    try:
        result = float(1 - residual / total)
    except OverflowError:
        raise HTTPException(status_code=422, detail="R-squared is outside the supported numeric range.")
    return {"operation": "r2_score", "count": len(a), "result": _finite_result(result)}


@router.get("/linear-fit")
def linear_fit(x: List[float] = Query(...), y: List[float] = Query(...)):
    """Fit an ordinary least-squares line with exact centered arithmetic."""
    if not 2 <= len(x) <= 1000 or len(x) != len(y) or any(not math.isfinite(v) for v in x + y):
        raise HTTPException(status_code=422, detail="Provide aligned x/y vectors of 2–1000 finite values.")
    a, b = [Fraction.from_float(v) for v in x], [Fraction.from_float(v) for v in y]
    mx, my = sum(a, Fraction()) / len(a), sum(b, Fraction()) / len(b)
    dx = [v - mx for v in a]
    denominator = sum((v * v for v in dx), Fraction())
    if not denominator:
        raise HTTPException(status_code=422, detail="Linear fitting requires nonconstant x values.")
    slope = sum((u * (v - my) for u, v in zip(dx, b)), Fraction()) / denominator
    intercept = my - slope * mx
    try:
        slope, intercept = float(slope), float(intercept)
    except OverflowError:
        raise HTTPException(status_code=422, detail="Line coefficients are outside the supported numeric range.")
    return {"operation": "linear_fit", "count": len(a), "slope": _finite_result(slope), "intercept": _finite_result(intercept)}


def _midranks(values):
    indices = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(values)
    start = 0
    while start < len(indices):
        end = start + 1
        while end < len(indices) and values[indices[end]] == values[indices[start]]:
            end += 1
        for index in indices[start:end]:
            ranks[index] = (start + 1 + end) / 2
        start = end
    return ranks


@router.get("/spearman")
def spearman(x: List[float] = Query(...), y: List[float] = Query(...)):
    if not 2 <= len(x) <= 1000 or len(x) != len(y) or any(not math.isfinite(v) for v in x + y):
        raise HTTPException(status_code=422, detail="Provide aligned vectors of 2–1000 finite values.")
    result = correlation(_midranks(x), _midranks(y))
    return {**result, "operation": "spearman"}


def _sample_points(x, y):
    if (not 2 <= len(x) <= 1000 or len(x) != len(y)
            or any(not math.isfinite(v) for v in x + y)
            or any(a >= b for a, b in zip(x, x[1:]))):
        raise HTTPException(status_code=422, detail="Provide 2–1000 finite paired points in increasing x order.")
    return [(Fraction(a), Fraction(b)) for a, b in zip(x, y)]


@router.get("/trapezoid")
def trapezoid(x: List[float] = Query(...), y: List[float] = Query(...)):
    points = _sample_points(x, y)
    area = sum((b - a) * (u + v) / 2 for (a, u), (b, v) in zip(points, points[1:]))
    try:
        result = float(area)
    except OverflowError:
        raise HTTPException(status_code=422, detail="Integral exceeds the supported numeric range.")
    return {"operation": "trapezoid", "count": len(x), "result": result}


@router.get("/interpolate")
def interpolate(at: float, x: List[float] = Query(...), y: List[float] = Query(...)):
    points = _sample_points(x, y)
    if not x[0] <= at <= x[-1]:
        raise HTTPException(status_code=422, detail="Query point must lie within the sample range.")
    right = next(i for i in range(1, len(x)) if at <= x[i])
    a, u = points[right - 1]
    b, v = points[right]
    value = u + (Fraction(at) - a) * (v - u) / (b - a)
    return {"operation": "interpolate", "count": len(x), "result": float(value)}


def _shifted_exponentials(values):
    if not 1 <= len(values) <= 1000 or any(not math.isfinite(v) for v in values):
        raise HTTPException(status_code=422, detail="Provide 1–1000 finite values.")
    peak = max(values)
    return peak, [math.exp(v - peak) for v in values]


@router.get("/softmax")
def softmax(values: List[float] = Query(...)):
    _, weights = _shifted_exponentials(values)
    total = math.fsum(weights)
    return {"operation": "softmax", "count": len(values), "result": [v / total for v in weights]}


@router.get("/log-sum-exp")
def log_sum_exp(values: List[float] = Query(...)):
    peak, weights = _shifted_exponentials(values)
    weights.remove(1.0)
    result = peak + math.log1p(math.fsum(weights))
    return {"operation": "log_sum_exp", "count": len(values), "result": _finite_result(result)}


def _binary_labels(labels):
    if not 1 <= len(labels) <= 1000 or any(v not in ("0", "1") for v in labels):
        raise HTTPException(status_code=422, detail="Supply 1–1000 binary labels (0 or 1).")
    return [int(v) for v in labels]


@router.get("/binary-metrics")
def binary_metrics(actual: List[str] = Query(...), predicted: List[str] = Query(...)):
    """Compute a confusion matrix with explicit undefined ratios."""
    truth, guesses = _binary_labels(actual), _binary_labels(predicted)
    if len(truth) != len(guesses):
        raise HTTPException(status_code=422, detail="Label vectors must be aligned.")
    tp = sum(a * b for a, b in zip(truth, guesses))
    fp, fn = sum(guesses) - tp, sum(truth) - tp
    tn = len(truth) - tp - fp - fn
    return {
        "operation": "binary_metrics", "count": len(truth),
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "accuracy": (tp + tn) / len(truth),
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
    }


@router.get("/roc-auc")
def roc_auc(actual: List[str] = Query(...), scores: List[float] = Query(...)):
    """Evaluate ranking quality via the Mann–Whitney rank statistic."""
    truth = _binary_labels(actual)
    if len(truth) != len(scores) or any(not math.isfinite(v) for v in scores):
        raise HTTPException(status_code=422, detail="Supply one finite score per label.")
    positives = sum(truth)
    negatives = len(truth) - positives
    if not positives or not negatives:
        raise HTTPException(status_code=422, detail="ROC AUC requires both classes.")
    rank_sum = sum(rank for rank, label in zip(_midranks(scores), truth) if label)
    wins = rank_sum - positives * (positives + 1) / 2
    return {"operation": "roc_auc", "count": len(truth), "result": wins / (positives * negatives)}


@router.get("/average-precision")
def average_precision(actual: List[str] = Query(...), scores: List[float] = Query(...)):
    """Integrate threshold precision against recall increments, grouping ties."""
    truth = _binary_labels(actual)
    if len(truth) != len(scores) or any(not math.isfinite(v) for v in scores):
        raise HTTPException(status_code=422, detail="Supply one finite score per label.")
    positives = sum(truth)
    if not positives:
        raise HTTPException(status_code=422, detail="Average precision requires a positive label.")
    ranked = sorted(zip(scores, truth), reverse=True)
    hits = group_hits = 0
    contributions = []
    for seen, (score, label) in enumerate(ranked, start=1):
        hits += label
        group_hits += label
        if seen == len(ranked) or ranked[seen][0] != score:
            contributions.append(group_hits * hits / seen)
            group_hits = 0
    return {"operation": "average_precision", "count": len(truth),
            "result": math.fsum(contributions) / positives}


@router.get("/brier-score")
def brier_score(actual: List[str] = Query(...), probabilities: List[float] = Query(...)):
    """Return the binary Brier score without thresholding probabilities."""
    truth = _binary_labels(actual)
    if len(truth) != len(probabilities) or any(not 0 <= p <= 1 for p in probabilities):
        raise HTTPException(status_code=422, detail="Supply one probability in [0, 1] per label.")
    error = math.fsum((label - p) ** 2 for label, p in zip(truth, probabilities))
    return {"operation": "brier_score", "count": len(truth), "result": error / len(truth)}


def _probability_pairs(actual, probabilities):
    truth = _binary_labels(actual)
    if len(truth) != len(probabilities) or any(not 0 <= p <= 1 for p in probabilities):
        raise HTTPException(status_code=422, detail="Supply one probability in [0, 1] per label.")
    return list(zip(truth, probabilities))


@router.get("/log-loss")
def log_loss(actual: List[str] = Query(...), probabilities: List[float] = Query(...)):
    pairs = _probability_pairs(actual, probabilities)
    if any((a and p == 0) or (not a and p == 1) for a, p in pairs):
        raise HTTPException(status_code=422, detail="Observed outcome has zero probability.")
    loss = math.fsum(-math.log(p) if a else -math.log1p(-p) for a, p in pairs)
    return {"count": len(pairs), "result": loss / len(pairs)}


@router.get("/calibration")
def calibration(actual: List[str] = Query(...), probabilities: List[float] = Query(...),
                bins: int = Query(10, ge=1, le=100)):
    from bisect import bisect_right

    pairs = _probability_pairs(actual, probabilities)
    edges = [i / bins for i in range(1, bins)]
    groups = [[] for _ in range(bins)]
    for label, p in pairs:
        groups[bisect_right(edges, p)].append((label, p))
    rows = []
    errors = []
    for index, group in enumerate(groups):
        if not group:
            continue
        count = len(group)
        mean = math.fsum(p for _, p in group) / count
        rate = sum(a for a, _ in group) / count
        rows.append({"index": index, "count": count, "mean": mean, "rate": rate})
        errors.append(count * abs(rate - mean))
    return {"bins": rows, "error": math.fsum(errors) / len(pairs)}


@router.get("/threshold-curve")
def threshold_curve(actual: List[str] = Query(...), scores: List[float] = Query(...)):
    truth = _binary_labels(actual)
    positives = sum(truth)
    negatives = len(truth) - positives
    if (not positives or not negatives or len(scores) != len(truth)
            or any(not math.isfinite(v) for v in scores)):
        raise HTTPException(status_code=422, detail="Provide both classes and one finite score per label.")
    ranked = sorted(zip(scores, truth), reverse=True)
    points = []
    tp = 0
    for seen, (threshold, label) in enumerate(ranked, 1):
        tp += label
        if seen < len(ranked) and ranked[seen][0] == threshold:
            continue
        fp = seen - tp
        points.append({"threshold": threshold, "tp": tp, "fp": fp, "tn": negatives - fp,
                       "fn": positives - tp, "precision": tp / seen, "recall": tp / positives,
                       "false_positive_rate": fp / negatives})
    return {"points": points, "count": len(points)}


@router.get("/matthews")
def matthews(actual: List[str] = Query(...), predicted: List[str] = Query(...)):
    counts = binary_metrics(actual, predicted)
    tp, fp, tn, fn = (counts[key] for key in ("tp", "fp", "tn", "fn"))
    scale = (tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)
    if not scale:
        raise HTTPException(status_code=422, detail="Matthews correlation requires nonconstant labels.")
    return {"count": len(actual), "result": (tp * tn - fp * fn) / math.sqrt(scale)}


@router.get("/cohen-kappa")
def cohen_kappa(left: List[str] = Query(...), right: List[str] = Query(...)):
    from collections import Counter

    n = len(left)
    if not 1 <= n <= 1000 or n != len(right) or any(len(v) > 128 or not v.strip() for v in left + right):
        raise HTTPException(status_code=422, detail="Provide paired nonblank categories up to 128 characters.")
    first, second = Counter(left), Counter(right)
    expected = sum(count * second[label] for label, count in first.items())
    if expected == n * n:
        raise HTTPException(status_code=422, detail="Expected agreement is one.")
    observed = sum(a == b for a, b in zip(left, right))
    return {"count": n, "result": (n * observed - expected) / (n * n - expected)}


@router.get("/best-f1")
def best_f1(actual: List[str] = Query(...), scores: List[float] = Query(...)):
    """Maximize F1 over observed thresholds, preferring the highest on ties."""
    points = threshold_curve(actual, scores)["points"]

    def f1(point):
        hits = 2 * point["tp"]
        return hits / (hits + point["fp"] + point["fn"])

    # The curve visits thresholds in descending order, grouping equal scores.
    best = max(points, key=f1)
    return {**best, "f1": f1(best), "count": len(actual)}


def _forecast_vectors(*vectors):
    n = len(vectors[0])
    if not 1 <= n <= 1000 or any(len(v) != n or not all(map(math.isfinite, v)) for v in vectors):
        raise HTTPException(status_code=422, detail="Supply aligned vectors of 1–1000 finite values.")
    return [[Fraction(x) for x in v] for v in vectors]


def _forecast_result(value):
    try:
        return _finite_result(float(value))
    except OverflowError:
        raise HTTPException(status_code=422, detail="Forecast metric exceeds the numeric range.")


@router.get("/pinball-loss")
def pinball_loss(actual: List[float] = Query(...), predicted: List[float] = Query(...), q: float = 0.5):
    """Mean quantile loss for 0 < q < 1, default 0.5."""
    a, b = _forecast_vectors(actual, predicted)
    if not 0 < q < 1:
        raise HTTPException(status_code=422, detail="q must lie strictly between zero and one.")
    weight = Fraction(q)
    loss = sum((x - y) * (weight if x >= y else weight - 1) for x, y in zip(a, b))
    return {"result": _forecast_result(loss / len(a)), "count": len(a)}


@router.get("/percentage-errors")
def percentage_errors(actual: List[float] = Query(...), predicted: List[float] = Query(...)):
    """WAPE is null for all-zero actuals. SMAPE uses zero for paired zeros. Both are percentages."""
    a, b = _forecast_vectors(actual, predicted)
    total = sum(map(abs, a))
    error = sum(abs(x - y) for x, y in zip(a, b))
    symmetric = sum(abs(x - y) / (abs(x) + abs(y)) for x, y in zip(a, b) if x or y)
    return {"wape": _forecast_result(100 * error / total) if total else None,
            "smape": _forecast_result(200 * symmetric / len(a)), "count": len(a)}


@router.get("/huber-loss")
def huber_loss(actual: List[float] = Query(...), predicted: List[float] = Query(...), delta: float = 1.0):
    """Mean Huber loss with positive delta, default 1."""
    a, b = _forecast_vectors(actual, predicted)
    if not math.isfinite(delta) or delta <= 0:
        raise HTTPException(status_code=422, detail="delta must be positive and finite.")
    limit = Fraction(delta)
    errors = (abs(x - y) for x, y in zip(a, b))
    loss = sum(e * e / 2 if e <= limit else limit * (e - limit / 2) for e in errors)
    return {"result": _forecast_result(loss / len(a)), "count": len(a)}


@router.get("/interval-coverage")
def interval_coverage(actual: List[float] = Query(...), lower: List[float] = Query(...), upper: List[float] = Query(...)):
    """Inclusive coverage fraction and mean interval width."""
    a, lows, highs = _forecast_vectors(actual, lower, upper)
    if any(lo > hi for lo, hi in zip(lows, highs)):
        raise HTTPException(status_code=422, detail="Lower bounds must not exceed upper bounds.")
    hits = sum(lo <= x <= hi for x, lo, hi in zip(a, lows, highs))
    width = sum(hi - lo for lo, hi in zip(lows, highs))
    return {"coverage": hits / len(a), "mean_width": _forecast_result(width / len(a)), "count": len(a)}


@router.get("/mase")
def mase(actual: List[float] = Query(...), predicted: List[float] = Query(...), history: List[float] = Query(...), lag: int = 1):
    """Mean absolute scaled error against training history with seasonal lag, default 1."""
    a, b = _forecast_vectors(actual, predicted)
    series, = _forecast_vectors(history)
    if not 1 <= lag < len(series):
        raise HTTPException(status_code=422, detail="Lag must be positive and shorter than history.")
    scale = sum(abs(x - y) for x, y in zip(series, series[lag:])) / (len(series) - lag)
    if not scale:
        raise HTTPException(status_code=422, detail="Training scale is zero.")
    error = sum(abs(x - y) for x, y in zip(a, b)) / len(a)
    return {"result": _forecast_result(error / scale), "count": len(a)}


@router.get("/directional-accuracy")
def directional_accuracy(actual: List[float] = Query(...), predicted: List[float] = Query(...)):
    """Fraction of consecutive changes with matching signs, counting flat as a separate direction."""
    a, b = _forecast_vectors(actual, predicted)
    if len(a) < 2:
        raise HTTPException(status_code=422, detail="At least two observations are required.")

    def directions(series):
        return [(y > x) - (y < x) for x, y in zip(series, series[1:])]

    matches = sum(x == y for x, y in zip(directions(a), directions(b)))
    return {"result": matches / (len(a) - 1), "comparisons": len(a) - 1}


@router.get("/interval-score")
def interval_score(actual: List[float] = Query(...), lower: List[float] = Query(...), upper: List[float] = Query(...), alpha: float = 0.1):
    """Mean interval score with miscoverage alpha in (0,1), default 0.1."""
    a, lows, highs = _forecast_vectors(actual, lower, upper)
    if not 0 < alpha < 1 or any(lo > hi for lo, hi in zip(lows, highs)):
        raise HTTPException(status_code=422, detail="Require ordered bounds and 0 < alpha < 1.")
    penalty = 2 / Fraction(alpha)
    score = sum(hi - lo + penalty * max(lo - x, x - hi, 0)
                for x, lo, hi in zip(a, lows, highs))
    return {"result": _forecast_result(score / len(a)), "count": len(a)}


@router.get("/forecast-bias")
def forecast_bias(actual: List[float] = Query(...), predicted: List[float] = Query(...)):
    """Mean predicted minus actual with over, under and exact counts."""
    a, b = _forecast_vectors(actual, predicted)
    errors = [y - x for x, y in zip(a, b)]
    return {"result": _forecast_result(sum(errors) / len(a)),
            "over": sum(e > 0 for e in errors), "under": sum(e < 0 for e in errors),
            "exact": errors.count(0)}


@router.get("/median-absolute-error")
def median_absolute_error(actual: List[float] = Query(...), predicted: List[float] = Query(...)):
    """Median absolute prediction error with midpoint for even samples."""
    a, b = _forecast_vectors(actual, predicted)
    errors = sorted(abs(y - x) for x, y in zip(a, b))
    n = len(errors)
    median = (errors[(n - 1) // 2] + errors[n // 2]) / 2
    return {"result": _forecast_result(median), "count": n}


@router.get("/concordance")
def concordance(actual: List[float] = Query(...), predicted: List[float] = Query(...)):
    """Lin concordance using population moments. Equal constant series are undefined."""
    a, b = _forecast_vectors(actual, predicted)
    n = len(a)
    if n < 2:
        raise HTTPException(status_code=422, detail="Provide at least two pairs.")
    ma, mb = sum(a) / n, sum(b) / n
    spread = sum((x - ma)**2 + (y - mb)**2 for x, y in zip(a, b)) + n * (ma - mb)**2
    if not spread:
        raise HTTPException(status_code=422, detail="Equal constant series have no variation.")
    cross = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return {"result": _forecast_result(2 * cross / spread), "count": n}


@router.get("/rolling-center")
def rolling_center(values: List[float] = Query(...), window: int = 2):
    """Return complete trailing windows only. Window defaults to two."""
    from bisect import bisect_left, insort

    data, = _forecast_vectors(values)
    if not 1 <= window <= len(data):
        raise HTTPException(status_code=422, detail="Window must fit the series.")
    ordered, means, medians = [], [], []
    total = Fraction()
    for i, value in enumerate(data):
        if i >= window:
            expired = data[i - window]
            ordered.pop(bisect_left(ordered, expired))
            total -= expired
        insort(ordered, value)
        total += value
        if len(ordered) == window:
            means.append(float(total / window))
            medians.append(float((ordered[(window - 1) // 2] + ordered[window // 2]) / 2))
    return {"means": means, "medians": medians}


@router.get("/seasonal-difference")
def seasonal_difference(values: List[float] = Query(...), lag: int = 1):
    """Subtract the observation lag steps earlier. Lag defaults to one."""
    data, = _forecast_vectors(values)
    if not 1 <= lag < len(data):
        raise HTTPException(status_code=422, detail="Require a positive lag shorter than the series.")
    return {"result": [_forecast_result(b - a) for a, b in zip(data, data[lag:])]}


@router.get("/autocorrelation")
def autocorrelation(values: List[float] = Query(...), lag: int = 1):
    """Biased sample autocorrelation with lag one by default."""
    data, = _forecast_vectors(values)
    if not 0 <= lag < len(data):
        raise HTTPException(status_code=422, detail="Lag is outside the series.")
    mean = sum(data) / len(data)
    centered = [x - mean for x in data]
    energy = sum(x * x for x in centered)
    if not energy:
        raise HTTPException(status_code=422, detail="Autocorrelation requires variation.")
    product = sum(x * y for x, y in zip(centered, centered[lag:]))
    return {"result": float(product / energy), "pairs": len(data) - lag}


@router.get("/exponential-smoothing")
def exponential_smoothing(values: List[float] = Query(...), alpha: float = 0.5):
    """Initialize with the first observation and weight each new value by alpha in (0,1]."""
    data, = _forecast_vectors(values)
    if not 0 < alpha <= 1:
        raise HTTPException(status_code=422, detail="Alpha must be in (0, 1].")
    result = [float(data[0])]
    weight = Fraction(alpha)
    for x in data[1:]:
        result.append(float(weight * x + (1 - weight) * Fraction(result[-1])))
    return {"result": result, "forecast": result[-1]}


@router.get("/max-drawdown")
def max_drawdown(values: List[float] = Query(...)):
    """Positive series only. Returns a fractional decline and zero-based peak and trough positions."""
    data, = _forecast_vectors(values)
    if min(data) <= 0:
        raise HTTPException(status_code=422, detail="Drawdown requires positive levels.")
    peak = start = end = 0
    worst = Fraction()
    for i, level in enumerate(data):
        if level > data[peak]:
            peak = i
        drop = (data[peak] - level) / data[peak]
        if drop > worst:
            worst, start, end = drop, peak, i
    return {"result": float(worst), "peak": start, "trough": end}


@router.get("/detrend")
def detrend(values: List[float] = Query(...)):
    """Return least-squares residuals and slope per step for two or more observations."""
    data, = _forecast_vectors(values)
    n = len(data)
    if n < 2:
        raise HTTPException(status_code=422, detail="Supply two or more samples.")
    center = Fraction(n - 1, 2)
    mean = sum(data) / n
    slope = sum((i - center) * x for i, x in enumerate(data)) / Fraction(n * (n*n - 1), 12)
    residuals = [_forecast_result(x - mean - slope * (i - center)) for i, x in enumerate(data)]
    return {"result": residuals, "slope": _forecast_result(slope)}


@router.get("/weighted-window")
def weighted_window(values: List[float] = Query(...), weights: List[float] = Query(...)):
    """Weights run oldest to newest. Return complete windows only."""
    data, = _forecast_vectors(values)
    kernel, = _forecast_vectors(weights)
    width = len(kernel)
    total = sum(kernel)
    if width > len(data) or min(kernel) < 0 or not total:
        raise HTTPException(status_code=422, detail="Use a fitting nonnegative kernel with positive weight.")
    result = [float(sum(data[i+j] * w for j, w in enumerate(kernel)) / total)
              for i in range(len(data) - width + 1)]
    return {"result": result}


@router.get("/seasonal-profile")
def seasonal_profile(values: List[float] = Query(...), period: int = 2):
    """Mean and sample count by phase, starting at phase zero."""
    data, = _forecast_vectors(values)
    if not 2 <= period <= len(data):
        raise HTTPException(status_code=422, detail="Provide at least one complete cycle of length two or more.")
    groups = [data[i::period] for i in range(period)]
    return {"means": [float(sum(group) / len(group)) for group in groups],
            "counts": [len(group) for group in groups]}


@router.get("/local-peaks")
def local_peaks(values: List[float] = Query(...), min_rise: float = 0.0):
    """Return zero-based plateau midpoints rounded down. Boundary peaks are excluded."""
    data, = _forecast_vectors(values)
    if len(data) < 3 or not math.isfinite(min_rise) or min_rise < 0:
        raise HTTPException(status_code=422, detail="Need three samples and a finite nonnegative minimum rise.")
    indices = []
    start = 0
    for end in range(len(data) - 1):
        if data[end] == data[end + 1]:
            continue
        if start:
            rise = data[end] - max(data[start-1], data[end+1])
            if rise > 0 and rise >= min_rise:
                indices.append((start + end) // 2)
        start = end + 1
    return {"indices": indices}


@router.get("/cumulative-trapezoid")
def cumulative_trapezoid(values: List[float] = Query(...), spacing: float = 1.0):
    """Cumulative trapezoid areas starting at zero with positive sample spacing."""
    data, = _forecast_vectors(values)
    if len(data) < 2 or not math.isfinite(spacing) or spacing <= 0:
        raise HTTPException(status_code=422, detail="Require two samples and positive finite spacing.")
    total = Fraction()
    step = Fraction(spacing) / 2
    areas = [0.0]
    for a, b in zip(data, data[1:]):
        total += step * (a + b)
        areas.append(_forecast_result(total))
    return {"result": areas}


@router.get("/iqr-outliers")
def iqr_outliers(values: List[float] = Query(...), factor: float = 1.5):
    """Zero-based indices strictly outside the quartiles expanded by factor times IQR."""
    data, = _forecast_vectors(values)
    if len(data) < 4 or not math.isfinite(factor) or factor < 0:
        raise HTTPException(status_code=422, detail="Require four samples and a nonnegative finite factor.")
    ordered = sorted(data)

    def quartile(k):
        i, remainder = divmod(k * (len(data) - 1), 4)
        return ordered[i] + (ordered[i+1] - ordered[i]) * remainder / 4

    low, high = quartile(1), quartile(3)
    margin = Fraction(factor) * (high - low)
    return {"indices": [i for i, x in enumerate(data) if not low - margin <= x <= high + margin],
            "q1": float(low), "q3": float(high)}


@router.get("/run-lengths")
def run_lengths(values: List[float] = Query(...)):
    """Return each consecutive value, its zero-based start and duration in samples."""
    data, = _forecast_vectors(values)
    starts = [0] + [i for i in range(1, len(data)) if data[i] != data[i-1]]
    stops = starts[1:] + [len(data)]
    return {"starts": starts, "lengths": [end - start for start, end in zip(starts, stops)],
            "levels": [float(data[i]) for i in starts]}


@router.get("/rolling-range")
def rolling_range(values: List[float] = Query(...), window: int = 2):
    """Minimum and maximum in each full trailing window."""
    from collections import deque

    data, = _forecast_vectors(values)
    if not 1 <= window <= len(data):
        raise HTTPException(status_code=422, detail="Window must fit the series.")
    lows, highs = deque(), deque()
    minima, maxima = [], []
    for i, x in enumerate(data):
        for queue in (lows, highs):
            if queue and queue[0] <= i - window:
                queue.popleft()
        while lows and data[lows[-1]] >= x:
            lows.pop()
        while highs and data[highs[-1]] <= x:
            highs.pop()
        lows.append(i)
        highs.append(i)
        if i + 1 >= window:
            minima.append(values[lows[0]])
            maxima.append(values[highs[0]])
    return {"minima": minima, "maxima": maxima}


@router.get("/weighted-quantile")
def weighted_quantile(values: List[float] = Query(...), weights: List[float] = Query(...), q: float = 0.5):
    """Select the first value reaching the requested cumulative mass, ignoring zero weights."""
    data, mass = _forecast_vectors(values, weights)
    if not 0 <= q <= 1 or min(mass) < 0 or not sum(mass):
        raise HTTPException(status_code=422, detail="Require q in [0,1] and positive total nonnegative mass.")
    # Treat the decimal quantile supplied over HTTP as a decimal boundary.
    # Otherwise q=0.1 has a binary representation just above one tenth.
    mass = [Fraction(str(weight)) for weight in weights]
    target = Fraction(str(q)) * sum(mass)
    cumulative = Fraction()
    for x, weight in sorted(zip(data, mass)):
        cumulative += weight
        if weight and cumulative >= target:
            return {"result": float(x)}


@router.get("/trimmed-mean")
def trimmed_mean(values: List[float] = Query(...), proportion: float = 0.1):
    """Discard floor(n times proportion) values from each tail before averaging."""
    data, = _forecast_vectors(values)
    if not 0 <= proportion < 0.5:
        raise HTTPException(status_code=422, detail="Trim proportion must be in [0,0.5).")
    cut = int(Fraction(str(proportion)) * len(data))
    kept = sorted(data)[cut:len(data)-cut]
    return {"result": float(sum(kept) / len(kept)), "retained": len(kept)}


@router.get("/winsorize")
def winsorize(values: List[float] = Query(...), count: int = 1):
    """Replace the lowest and highest count observations with the nearest retained boundary."""
    data, = _forecast_vectors(values)
    if count < 0 or 2 * count >= len(data):
        raise HTTPException(status_code=422, detail="Retain at least one sample with a nonnegative count.")
    ordered = sorted(data)
    low, high = ordered[count], ordered[-1-count]
    return {"result": [float(max(low, min(x, high))) for x in data],
            "changed": sum(x < low or x > high for x in data)}


@router.get("/empirical-cdf")
def empirical_cdf(values: List[float] = Query(...), thresholds: List[float] = Query(...)):
    """Return the fraction at or below each threshold in query order."""
    from bisect import bisect_right

    data, = _forecast_vectors(values)
    points, = _forecast_vectors(thresholds)
    data.sort()
    return {"result": [bisect_right(data, x) / len(data) for x in points]}


@router.get("/histogram")
def histogram(values: List[float] = Query(...), edges: List[float] = Query(...)):
    """Left-closed bins include the last upper edge. Report underflow and overflow separately."""
    from bisect import bisect_right

    data, = _forecast_vectors(values)
    bounds, = _forecast_vectors(edges)
    if len(bounds) < 2 or any(a >= b for a, b in zip(bounds, bounds[1:])):
        raise HTTPException(status_code=422, detail="Provide at least two strictly increasing edges.")
    counts = [0] * (len(bounds) - 1)
    under = over = 0
    for x in data:
        if x < bounds[0]:
            under += 1
        elif x > bounds[-1]:
            over += 1
        else:
            counts[min(bisect_right(bounds, x) - 1, len(counts) - 1)] += 1
    return {"counts": counts, "underflow": under, "overflow": over}


@router.get("/sample-ranks")
def sample_ranks(values: List[float] = Query(...), ties: str = "average"):
    """One-based ranks in input order with average, dense or competition ties."""
    data, = _forecast_vectors(values)
    if ties == "average":
        return {"result": _midranks(data)}
    if ties not in ("dense", "competition"):
        raise HTTPException(status_code=422, detail="Use average, dense or competition ties.")
    ranks = {}
    for index, value in enumerate(sorted(data), 1):
        if value not in ranks:
            ranks[value] = index if ties == "competition" else len(ranks) + 1
    return {"result": [ranks[x] for x in data]}


def _cdf_steps(left, right):
    """Yield the right-continuous CDF difference after each distinct value."""
    from collections import Counter
    a, b = Counter(left), Counter(right)
    gap = Fraction(0)
    for x in sorted(a.keys() | b.keys()):
        gap += Fraction(a[x], len(left)) - Fraction(b[x], len(right))
        yield x, gap


@router.get("/ks-distance")
def ks_distance(left: List[float] = Query(...), right: List[float] = Query(...)):
    """Two-sample Kolmogorov-Smirnov statistic without a p-value."""
    a, = _forecast_vectors(left)
    b, = _forecast_vectors(right)
    return {"result": float(max(abs(gap) for _, gap in _cdf_steps(a, b)))}


@router.get("/wasserstein-distance")
def wasserstein_distance(left: List[float] = Query(...), right: List[float] = Query(...)):
    """Integrate absolute CDF gaps over the pooled sample support."""
    a, = _forecast_vectors(left)
    b, = _forecast_vectors(right)
    area = gap = previous = Fraction(0)
    for point, current in _cdf_steps(a, b):
        area += (point - previous) * abs(gap)
        previous, gap = point, current
    return {"result": _forecast_result(area)}


@router.get("/cliffs-delta")
def cliffs_delta(left: List[float] = Query(...), right: List[float] = Query(...)):
    """Probability of left exceeding right minus the reverse probability."""
    from bisect import bisect_left, bisect_right
    a, = _forecast_vectors(left)
    b, = _forecast_vectors(right)
    b.sort()
    score = sum(bisect_left(b, x) - (len(b) - bisect_right(b, x)) for x in a)
    return {"result": score / (len(a) * len(b))}
