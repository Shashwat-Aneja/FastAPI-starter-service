import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

def test_linear_quantiles_with_extreme_finite_values():
    cases=[([1,3,5,7],.25,2.5),([-1.7e308,1.7e308],.5,0),([1.7e308,1.7e308],.5,1.7e308),([9],1,9)]
    for values,q,expected in cases:
        result=client.get('/math/quantile',params=[('q',q)]+[('values',v) for v in values])
        assert result.status_code==200 and result.json()['result']==pytest.approx(expected)

def test_bad_quantile_is_rejected():
    for q in [-.1,1.1,'nan']:
        assert client.get('/math/quantile',params={'q':q,'values':1}).status_code==422


def test_decimal_quantile_at_exact_order_statistic():
    response = client.get('/math/quantile', params=[('q', .3)] +
                          [('values', v) for v in [-1e300]*3+[0]*8])
    assert response.status_code == 200
    assert response.json()['result'] == 0
