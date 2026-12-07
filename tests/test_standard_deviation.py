import math
import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

@pytest.mark.parametrize('values,sample,expected',[([1,2,3],False,math.sqrt(2/3)),([1,2,3],True,1),([1e308,-1e308],False,1e308),([1e308,-1e308],True,math.sqrt(2)*1e308),([1e-300,-1e-300],False,1e-300),([1e308,1e308],False,0),([-1.7e308,1.7e308,1.7e308],False,math.sqrt(8/9)*1.7e308)])
def test_standard_deviation_avoids_center_and_square_range_failures(values,sample,expected):
    response=client.get('/math/standard-deviation',params=[('values',v) for v in values]+[('sample',str(sample).lower())])
    assert response.status_code==200
    assert response.json()['result']==pytest.approx(expected,rel=1e-12,abs=0)

@pytest.mark.parametrize('values,sample',[([],False),([1],True),(['nan'],False),(['inf'],False),([1]*1001,False),([-1.7e308,1.7e308],True)])
def test_bad_populations_or_unrepresentable_spread_return_422(values,sample):
    assert client.get('/math/standard-deviation',params=[('values',v) for v in values]+[('sample',str(sample).lower())]).status_code==422
