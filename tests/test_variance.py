import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

@pytest.mark.parametrize('sample,expected',[(False,2/3),(True,1)])
def test_population_and_sample_divisors(sample,expected):
    response=client.get('/math/variance',params=[('values',1),('values',2),('values',3),('sample',str(sample).lower())])
    assert response.status_code==200
    assert response.json()['result']==pytest.approx(expected)
    assert response.json()['mean']==2

def test_identical_extreme_values_do_not_overflow_center_or_squares():
    r=client.get('/math/variance',params=[('values',1e308),('values',1e308)])
    assert r.status_code==200 and r.json()['result']==0

@pytest.mark.parametrize('values,sample',[([],False),([1],True),(['nan'],False),(['inf'],False),([1e308,-1e308],False),([1]*1001,False)])
def test_invalid_or_unrepresentable_variance_is_controlled(values,sample):
    assert client.get('/math/variance',params=[('values',v) for v in values]+[('sample',str(sample).lower())]).status_code==422
