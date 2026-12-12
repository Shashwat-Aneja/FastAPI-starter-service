import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)
def request(x,y):return client.get('/math/linear-fit',params=[('x',v) for v in x]+[('y',v) for v in y])
@pytest.mark.parametrize('x,y,slope,intercept',[([0,1,2],[1,3,5],2,1),([1,2,3],[7,7,7],0,7),([-1e308,1e308],[-1,1],1e-308,0),([1e-308,2e-308],[1,2],1e308,0)])
def test_centered_line_fit_avoids_intermediate_range_errors(x,y,slope,intercept):
    response=request(x,y);assert response.status_code==200
    body=response.json();assert body['slope']==pytest.approx(slope,rel=1e-14,abs=0)
    assert body['intercept']==pytest.approx(intercept,abs=1e-14)
@pytest.mark.parametrize('x,y',[([1],[2]),([1,1],[2,3]),([1,2],[2]),(['inf',2],[1,2]),([1]*1001,[2]*1001),([1e308,1.1e308],[-1e308,1e308])])
def test_invalid_undefined_or_unrepresentable_fit_returns_422(x,y):assert request(x,y).status_code==422
