import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

@pytest.mark.parametrize('values,expected',[([1,2,4],12/7),([1e308,1e308],1e308),([5e-324,5e-324],5e-324),([1e-308,1e308],2e-308)])
def test_harmonic_mean_survives_reciprocal_extremes(values,expected):
    result=client.get('/math/harmonic-mean',params=[('values',v) for v in values])
    assert result.status_code==200
    assert result.json()['result']==pytest.approx(expected,rel=1e-12,abs=0)

@pytest.mark.parametrize('values',[[],[0],[-1],['nan'],['inf'],[1]*1001])
def test_rate_admission(values):
    assert client.get('/math/harmonic-mean',params=[('values',v) for v in values]).status_code==422
