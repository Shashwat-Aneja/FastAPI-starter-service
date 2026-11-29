import math
import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

def test_normalize_large_and_subnormal_vectors():
    for values in [[3,4],[1.7e308,1.7e308],[1e-320,0]]:
        result=client.get('/math/normalize',params=[('values',v) for v in values])
        assert result.status_code==200
        vector=result.json()['unit_vector']
        assert math.hypot(*vector)==pytest.approx(1) and all(math.isfinite(v) for v in vector)

def test_zero_nonfinite_and_oversized_vectors_are_rejected():
    for values in [[0,0],['inf'],[1]*1001]:
        assert client.get('/math/normalize',params=[('values',v) for v in values]).status_code==422
