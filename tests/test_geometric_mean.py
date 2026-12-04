import math
import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

@pytest.mark.parametrize('values,expected',[([1,4,16],4),([1e308,1e-308],1),([1e308]*3,1e308),([5e-324,1e308],math.sqrt(5e-324*1e308))])
def test_geometric_mean_avoids_intermediate_product_range_errors(values,expected):
    response=client.get('/math/geometric-mean',params=[('values',v) for v in values])
    assert response.status_code==200 and response.json()['result']==pytest.approx(expected,rel=1e-12,abs=0)

@pytest.mark.parametrize('values',[[],[0],[-1],['nan'],['inf'],[1]*1001])
def test_invalid_populations_fail_with_controlled_validation(values):
    assert client.get('/math/geometric-mean',params=[('values',v) for v in values]).status_code==422
