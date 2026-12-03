import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

@pytest.mark.parametrize('values,expected',[([3,4],(12.5)**0.5),([1e308,-1e308],1e308),([1e-300,-1e-300],1e-300),([0,0],0)])
def test_scaled_rms_avoids_intermediate_square_overflow_and_underflow(values,expected):
    response=client.get('/math/root-mean-square',params=[('values',v) for v in values])
    assert response.status_code==200
    assert response.json()['result']==pytest.approx(expected,rel=1e-12,abs=0)

@pytest.mark.parametrize('values',[[],['nan'],['inf'],list(range(1001))])
def test_invalid_populations_return_validation_errors(values):
    assert client.get('/math/root-mean-square',params=[('values',v) for v in values]).status_code==422
