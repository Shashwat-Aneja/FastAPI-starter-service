import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

@pytest.mark.parametrize('x,y,sample,expected',[([1,2,3],[2,4,6],False,4/3),([1,2,3],[2,4,6],True,2),([-1e308,1e308],[1e-308,-1e-308],False,-1),([1e308,1e308],[1e308,1e308],False,0),([1],[2],False,0)])
def test_exact_centered_covariance(x,y,sample,expected):
    response=client.get('/math/covariance',params=[('x',v) for v in x]+[('y',v) for v in y]+[('sample',str(sample).lower())])
    assert response.status_code==200
    assert response.json()['result']==pytest.approx(expected,rel=1e-12,abs=0)

@pytest.mark.parametrize('x,y,sample',[([],[],False),([1],[1,2],False),([1],[2],True),(['nan'],[1],False),([1]*1001,[1]*1001,False),([-1e308,1e308],[-1e308,1e308],False)])
def test_invalid_or_unrepresentable_covariance_returns_422(x,y,sample):
    assert client.get('/math/covariance',params=[('x',v) for v in x]+[('y',v) for v in y]+[('sample',str(sample).lower())]).status_code==422
