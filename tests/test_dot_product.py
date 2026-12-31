from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

def query(x,y):return [('x',v) for v in x]+[('y',v) for v in y]

def test_dot_product_preserves_representable_cancellation():
    assert client.get('/math/dot',params=query([1,2],[3,4])).json()['result']==11
    assert client.get('/math/dot',params=query([1e308,1e308],[1e308,-1e308])).json()['result']==0

def test_dot_product_rejects_mismatch_and_unrepresentable_result():
    assert client.get('/math/dot',params=query([1,2],[3])).status_code==422
    assert client.get('/math/dot',params=query([1e308],[1e308])).status_code==422


def test_dot_product_recovers_representable_sum_of_underflowing_products():
    assert client.get('/math/dot',params=query([1e-200]*20,[1e-124]*20)).json()['result']>0


def test_dot_product_uses_exact_fallback_for_nonzero_subnormal_products():
    assert client.get('/math/dot',params=query([1e-200]*20,[3e-124]*20)).json()['result']==6e-323


def test_dot_product_keeps_cancellation_between_rounded_normal_products():
    epsilon = 2**-27
    response = client.get('/math/dot', params=query([1+epsilon, 1], [1-epsilon, -1]))
    assert response.status_code == 200
    assert response.json()['result'] == -epsilon**2
