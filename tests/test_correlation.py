import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

@pytest.mark.parametrize('x,y,expected',[([1,2,3],[2,4,6],1),([1,2,3],[6,4,2],-1),([-1e308,1e308],[-1e-308,1e-308],1),([1,0,-1],[1,-2,1],0)])
def test_stable_centered_pearson_correlation(x,y,expected):
    result=client.get('/math/correlation',params=[('x',v) for v in x]+[('y',v) for v in y])
    assert result.status_code==200 and result.json()['result']==pytest.approx(expected,abs=1e-12)

@pytest.mark.parametrize('x,y',[([1],[2]),([1,1],[1,2]),([1,2],[2]),(['nan',2],[1,2]),([1]*1001,[2]*1001)])
def test_invalid_or_constant_vectors_are_rejected(x,y):
    assert client.get('/math/correlation',params=[('x',v) for v in x]+[('y',v) for v in y]).status_code==422
