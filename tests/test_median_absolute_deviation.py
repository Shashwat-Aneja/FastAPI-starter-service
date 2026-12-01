import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

@pytest.mark.parametrize('values,center,mad',[([1,2,3,100],2.5,1),([5],5,0),([-1e308,1e308],0,1e308),([1e308]*2,1e308,0)])
def test_robust_spread_without_intermediate_overflow(values,center,mad):
    response=client.get('/math/median-absolute-deviation',params=[('values',v) for v in values])
    assert response.status_code==200
    data=response.json();assert data['median']==pytest.approx(center) and data['result']==pytest.approx(mad) and data['scaled'] is False

@pytest.mark.parametrize('values',[[],['nan'],['inf'],list(range(1001))])
def test_invalid_samples_are_controlled_validation_errors(values):
    assert client.get('/math/median-absolute-deviation',params=[('values',v) for v in values]).status_code==422
