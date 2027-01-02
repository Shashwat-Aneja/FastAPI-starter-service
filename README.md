# FastAPI Starter Service
A clean, minimal, and production-ready FastAPI template designed for learning, prototyping, and building scalable Python backend services.

This project showcases:
- REST API fundamentals
- Structured routing
- Modular backend design
- Clean and readable Python code
- Practical experience with FastAPI and Uvicorn

## Features
- Lightweight REST API
- Modular routes (`/hello`, `/math`, `/time`)
- Automatic interactive API docs at `/docs`
- Health endpoint at `/healthz`
- Finite-number validation for arithmetic inputs and results
- Automated route tests

## Project Structure
```text
fastapi-starter-service/
├── main.py
├── requirements.txt
├── routes/
│   ├── hello.py
│   ├── math_ops.py
│   └── time_route.py
└── tests/
    └── test_math_routes.py
```

## Installation
Create and activate a virtual environment.

**macOS/Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the project and test dependencies:
```bash
python -m pip install -r requirements.txt
```

## Run the API
```bash
uvicorn main:app --reload
```

Open the interactive API documentation at http://127.0.0.1:8000/docs.

## Run Tests
```bash
python -m pytest -q
```

The math route tests cover normal arithmetic, division by zero, non-finite inputs, and arithmetic overflow. Invalid or non-finite operands return HTTP 422; division by zero returns HTTP 400; non-finite arithmetic results return HTTP 422.

## Example Requests
```bash
curl "http://127.0.0.1:8000/math/add?x=4&y=7"
curl "http://127.0.0.1:8000/time/now"
curl "http://127.0.0.1:8000/healthz"
```


## Modulo endpoint

The math router includes `GET /math/modulo?x=17&y=5`, which returns the remainder in the standard operation response shape:

```json
{"operation":"modulo","x":17.0,"y":5.0,"result":2.0}
```

The endpoint rejects non-finite operands with HTTP 422 and a zero divisor with HTTP 400.


## Service metadata

Use `GET /version` to retrieve the service title and configured application version as JSON. This is useful for quick deployment diagnostics without exposing environment variables or secrets.

Both `/healthz` and `/readyz` support HEAD probes with no response body. Health responses use `Cache-Control: no-store` to keep proxy caches from serving stale health status.

`GET /time/zone?name=Asia/Kolkata` returns the current instant with the requested IANA timezone offset. Unknown zones return HTTP 422.

`GET /math/statistics?values=1&values=2` returns count, minimum, maximum and an overflow-safe finite mean for 1–1000 repeated finite numeric values. Empty, non-finite or over-budget requests return 422; no external service is called.

`GET /time/convert?instant=2026-11-26T00:00:00Z&name=Asia/Kolkata` converts a supplied ISO 8601 instant without consulting the wall clock. An explicit UTC/numeric offset is required; naive dates, unsupported zones and out-of-range conversions return 422.

`GET /math/hypot?values=3&values=4` returns a stable Euclidean norm. Supply 1–1000 finite coordinates; an unrepresentable result returns 422.

`create_app(cors_origins=["https://example.com"])` builds an isolated service with opt-in browser CORS for GET/HEAD and X-Request-ID requests. Credentials are disabled. The default exported `app` retains CORS disabled. Configure literal trusted origins (or an explicit wildcard) in your server entry point; this factory does not deploy anything.

`GET /math/normalize?values=3&values=4` returns a unit vector for 1–1000 finite coordinates. Scaling before magnitude calculation supports representable unit directions even when the original norm would overflow. Zero vectors and invalid coordinates return 422.

`GET /math/quantile?q=0.25&values=1&values=3&values=5&values=7` returns the linear interpolated quantile at position `q*(n-1)`. Inputs are 1–1000 finite values and q in [0,1]. Rational interpolation avoids overflow from opposite extreme values or large same-sign midpoints; q=0/1 returns the minimum/maximum.

`GET /math/dot` accepts repeated equally sized `x` and `y` vectors (1–1000 finite coordinates). Compensated summation is used normally, with exact rational fallback when intermediate products overflow but the final result may be representable. Unrepresentable final results return 422.

`GET /math/weighted-mean` accepts 1–1000 repeated `values` and matching non-negative `weights`, with at least one positive weight. Exact rational accumulation avoids overflowing intermediate products or totals when the convex weighted mean is finite. Invalid/mismatched weights return 422.

`GET /math/median-absolute-deviation?values=1&values=2&values=3&values=100` returns the sample median and unscaled median absolute deviation. Accepts 1–1000 finite values. Exact rational intermediate medians/deviations prevent overflowing representable answers; invalid inputs return 422. No Gaussian consistency scale is applied.

`GET /math/cosine-similarity?x=3&x=4&y=-3&y=-4` compares equally sized nonzero vectors of 1–1000 finite coordinates. Independent scaling avoids overflowing/underflowing intermediate norms; roundoff is clamped to [-1,1]. Zero, nonfinite and mismatched vectors return 422.

`GET /math/root-mean-square?values=3&values=4` reports RMS over 1–1000 finite values. Scaling before squaring avoids overflowing or underflowing an otherwise representable RMS. Zero-only samples return zero; invalid populations return 422.

`GET /math/geometric-mean?values=1&values=4&values=16` computes the geometric mean of 1–1000 positive finite values using summed logarithms, avoiding intermediate product overflow/underflow. Results are clamped to the mathematical input range for roundoff; zero, negative and nonfinite samples return 422.

`GET /math/harmonic-mean?values=1&values=2` computes a bounded positive-rate average using exact reciprocal arithmetic before final float conversion. Accepts 1..1000 positive finite values.

`GET /math/variance?values=1&values=2` returns population variance by default; `sample=true` uses N-1 and requires at least two values. Exact rational centering avoids cancellation/overflow for equal large values; an unrepresentable float variance returns 422. Accepts at most 1000 finite values.

`GET /math/standard-deviation?values=1&values=2` computes population spread, or `sample=true` for N-1. Exact centering and scaled squares avoid intermediate variance overflow/underflow when the standard deviation remains representable. Accepts 1..1000 finite values; sample requires two. Unrepresentable final results return 422.

GET /math/covariance accepts paired x/y vectors of 1..1000 finite values. Population covariance is the default; sample=true uses N-1 and requires two. Exact centering/products avoid intermediate overflow and cancellation; an unrepresentable final float returns 422.

GET /math/correlation computes Pearson correlation for aligned nonconstant vectors of 2..1000 finite values. Exact centering and rational scaling avoid intermediate range failures before normalized float arithmetic. Constant vectors and invalid populations return 422; final rounding is clamped to [-1,1]. This is association, not evidence of causation.

GET /math/error-metrics accepts aligned actual/predicted vectors of 1..1000 finite values and returns count, MAE and RMSE in the input units. Exact absolute differences and scaled RMS avoid overflow in intermediate subtraction/squaring when final results fit. Mismatched, empty, nonfinite or excessive populations and unrepresentable final metrics return 422. All-zero errors return zero.

GET /math/r2-score evaluates aligned actual/predicted vectors of 2..1000 finite values against the mean baseline. Exact centered sums avoid intermediate square overflow/underflow. Negative scores are retained; constant actual values, invalid populations and unrepresentable final scores return 422.

GET /math/linear-fit returns slope/intercept for an ordinary least-squares line over aligned finite x/y vectors of 2..1000 values. Exact centering/products prevent intermediate range loss; coefficients are rounded to floats for JSON. Constant x, invalid populations or unrepresentable coefficients return 422; constant y is supported.

### GET `/math/spearman`

Compute Spearman correlation with average ranks for ties. Supply aligned nonconstant x and y vectors of length at least two. Repeat query keys for vector inputs. Maximum 1000 finite entries per vector. Invalid inputs return HTTP 422.

### GET `/math/trapezoid`

Integrate sampled y over strictly increasing x using the trapezoidal rule. Supply at least two aligned points. Repeat query keys for vector inputs. Maximum 1000 finite entries per vector. Invalid inputs return HTTP 422.

### GET `/math/interpolate`

Interpolate a value at query parameter at within sampled x and y data. Requires strictly increasing x and at least two aligned points. Extrapolation is rejected. Repeat query keys for vector inputs. Maximum 1000 finite entries per vector. Invalid inputs return HTTP 422.

### GET `/math/softmax`

Convert logits supplied as values to normalized probabilities in input order. Requires at least one logit. Repeat query keys for vector inputs. Maximum 1000 finite entries per vector. Invalid inputs return HTTP 422.

### GET `/math/log-sum-exp`

Combine log weights supplied as values without exponentiating the largest value directly. Requires at least one weight and returns the natural log of the sum of exponentials. Repeat query keys for vector inputs. Maximum 1000 finite entries per vector. Invalid inputs return HTTP 422.

### GET `/time/elapsed`

Pass start and end as YYYY-MM-DDTHH:MM:SS with optional 1–6 fractional digits and Z or ±HH:MM. Returns signed end minus start in microseconds. Invalid or out-of-range inputs return HTTP 422.

### GET `/time/epoch`

Supply instant using the same timestamp format as /time/elapsed. The microseconds string preserves integers beyond JavaScript safe precision. Invalid or out-of-range inputs return HTTP 422.

### GET `/time/from-epoch`

Supply integer microseconds since 1970 UTC and optional IANA name (default UTC). Invalid or out-of-range inputs return HTTP 422.

### GET `/time/resolve-local`

Supply local (YYYY-MM-DDTHH:MM:SS with optional 1–6 fractional digits) and IANA name. For a repeated time, supply fold=0 for the earlier instant or fold=1 for the later. Nonexistent times are rejected. Invalid or out-of-range inputs return HTTP 422.

### GET `/time/shift`

Supply instant as for /time/elapsed, signed integer microseconds and optional IANA name. Elapsed time is added in UTC before converting to the output zone. Invalid or out-of-range inputs return HTTP 422.

### GET `/math/binary-metrics`

Repeat actual and predicted for 1–1000 aligned binary labels (0 or 1). Returns TP, FP, TN, FN, accuracy, precision, recall and F1. Ratios with zero denominators are null. Invalid inputs return HTTP 422.

### GET `/math/roc-auc`

Repeat actual (0 or 1) and scores (finite, higher means more likely positive) for 2–1000 paired observations containing both classes. Tied positive-negative pairs receive half credit. Invalid inputs return HTTP 422.

### GET `/math/average-precision`

Repeat actual (0 or 1) and scores for 1–1000 aligned observations with at least one positive. Higher scores rank first. Equal scores share a threshold. The result sums precision weighted by each recall increase without interpolation. Invalid inputs return HTTP 422.

### GET `/math/brier-score`

Repeat actual (0 or 1) and probabilities (positive-class probability from 0 to 1) for 1–1000 paired samples. Returns mean squared probability error on the binary 0–1 scale. Lower is better. Invalid inputs return HTTP 422.

### GET `/math/log-loss`

Repeat actual (0 or 1) and probabilities for 1–1000 predictions. Returns mean negative log likelihood in nats. Assigning zero probability to the observed outcome gives an infinite loss and is rejected. Invalid inputs return HTTP 422.

### GET `/math/calibration`

Repeat actual and probabilities for 1–1000 binary predictions. Choose 1–100 equal-width bins (default 10). Nonempty bins show the mean prediction and observed positive fraction. A boundary belongs to the higher bin and 1 belongs to the last bin. Invalid inputs return HTTP 422.

### GET `/math/threshold-curve`

Repeat actual and finite scores for 1–1000 binary samples with both classes. Each point includes all scores at or above that threshold. Equal scores enter together in descending order. Invalid inputs return HTTP 422.

### GET `/math/matthews`

Repeat actual and predicted binary labels for 1–1000 paired predictions. Constant vectors are rejected because their correlation is undefined. Invalid inputs return HTTP 422.

### GET `/math/cohen-kappa`

Repeat left and right for 1–1000 aligned category labels of up to 128 characters. Labels are compared exactly. Returns unweighted Cohen’s kappa. A single shared category has undefined kappa. Invalid inputs return HTTP 422.

### Binary classification cutoff

`GET /math/best-f1?actual=1&actual=0&scores=0.9&scores=0.3` selects 0.9 with F1 of 1. Supply both classes and paired finite validation scores. Scores at or above the cutoff predict positive. Ties favor the highest cutoff. Evaluate on separate held-out data.

### Forecast evaluation

Use repeated query parameters for aligned finite vectors of 1–1000 observations.

- `GET /math/pinball-loss` · Mean quantile loss for 0 < q < 1, default 0.5. Inputs: actual, predicted, q.
- `GET /math/percentage-errors` · WAPE is null for all-zero actuals. SMAPE uses zero for paired zeros. Both are percentages. Inputs: actual, predicted.
- `GET /math/huber-loss` · Mean Huber loss with positive delta, default 1. Inputs: actual, predicted, delta.
- `GET /math/interval-coverage` · Inclusive coverage fraction and mean interval width. Inputs: actual, lower, upper.
- `GET /math/mase` · Mean absolute scaled error against training history with seasonal lag, default 1. Inputs: actual, predicted, history, lag.
- `GET /math/directional-accuracy` · Fraction of consecutive changes with matching signs, counting flat as a separate direction. Inputs: actual, predicted.
- `GET /math/interval-score` · Mean interval score with miscoverage alpha in (0,1), default 0.1. Inputs: actual, lower, upper, alpha.
- `GET /math/forecast-bias` · Mean predicted minus actual with over, under and exact counts. Inputs: actual, predicted.
- `GET /math/median-absolute-error` · Median absolute prediction error with midpoint for even samples. Inputs: actual, predicted.
- `GET /math/concordance` · Lin concordance using population moments. Equal constant series are undefined. Inputs: actual, predicted.
- `GET /math/rolling-center` · Return complete trailing windows only. Window defaults to two. Inputs: values, window.
- `GET /math/seasonal-difference` · Subtract the observation lag steps earlier. Lag defaults to one. Inputs: values, lag.
- `GET /math/autocorrelation` · Biased sample autocorrelation with lag one by default. Inputs: values, lag.
- `GET /math/exponential-smoothing` · Initialize with the first observation and weight each new value by alpha in (0,1]. Inputs: values, alpha.
- `GET /math/max-drawdown` · Positive series only. Returns a fractional decline and zero-based peak and trough positions. Inputs: values.
- `GET /math/detrend` · Return least-squares residuals and slope per step for two or more observations. Inputs: values.
- `GET /math/weighted-window` · Weights run oldest to newest. Return complete windows only. Inputs: values, weights.
- `GET /math/seasonal-profile` · Mean and sample count by phase, starting at phase zero. Inputs: values, period.
- `GET /math/local-peaks` · Return zero-based plateau midpoints rounded down. Boundary peaks are excluded. Inputs: values, min_rise.
- `GET /math/cumulative-trapezoid` · Cumulative trapezoid areas starting at zero with positive sample spacing. Inputs: values, spacing.
- `GET /math/iqr-outliers` · Zero-based indices strictly outside the quartiles expanded by factor times IQR. Inputs: values, factor.
- `GET /math/run-lengths` · Return each consecutive value, its zero-based start and duration in samples. Inputs: values.
- `GET /math/rolling-range` · Minimum and maximum in each full trailing window. Inputs: values, window.

### Distribution statistics

Use repeated query parameters for aligned finite vectors of 1–1000 observations.

- `GET /math/weighted-quantile` · Select the first value reaching the requested cumulative mass, ignoring zero weights. Inputs: values, weights, q.
- `GET /math/trimmed-mean` · Discard floor(n times proportion) values from each tail before averaging. Inputs: values, proportion.
- `GET /math/winsorize` · Replace the lowest and highest count observations with the nearest retained boundary. Inputs: values, count.
- `GET /math/empirical-cdf` · Return the fraction at or below each threshold in query order. Inputs: values, thresholds.
- `GET /math/histogram` · Left-closed bins include the last upper edge. Report underflow and overflow separately. Inputs: values, edges.
- `GET /math/sample-ranks` · One-based ranks in input order with average, dense or competition ties. Inputs: values, ties.

GET /math/ks-distance — Compute the maximum gap between two empirical CDFs. Supply repeated left and right parameters with 1–1000 finite values per sample. Sample lengths may differ.

GET /math/wasserstein-distance — Measure one-dimensional earth mover distance in sample units. Supply repeated left and right parameters with 1–1000 finite values per sample. Sample lengths may differ.

GET /math/cliffs-delta — Estimate signed ordinal effect size with ties contributing zero. Supply repeated left and right parameters with 1–1000 finite values per sample. Sample lengths may differ.


GET /time/overlap — Compute the intersection of two half-open intervals using UTC microseconds. Supply start, end, other_start and other_end. Empty intersections have null endpoints. Use timestamps with seconds and a UTC offset.

GET /time/bucket — Locate an instant in a fixed-length UTC window anchored at the Unix epoch. Supply instant and seconds (1–86400). The end is exclusive. Use timestamps with seconds and a UTC offset.

GET /time/local-calendar — Supply instant and optional IANA name (UTC by default) for the local date, ordinal day and ISO week fields.

GET /time/zone-info — Supply instant and IANA name. Returns offset and daylight adjustment in seconds, abbreviation and fold to distinguish repeated local hours.

GET /time/calendar-days — Subtract the local dates of start and end in name (default UTC). A 23-hour daylight-saving day counts as one date change.

GET /time/shift-months — Shift day (YYYY-MM-DD) by signed months. Clamp to the last day of the destination month.

GET /time/coverage — Pair repeated starts and ends (1–500 offset timestamps). Merge adjacent or overlapping half-open spans and total their duration in microseconds.

GET /time/gaps — Use start and end to bound a window. Supply repeated starts and ends as for coverage. Returns uncovered intervals clipped to that window.
