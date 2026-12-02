import pytest
from fastapi.testclient import TestClient
from main import app
c=TestClient(app)

@pytest.mark.parametrize('x,y,result',[([1e308,1e308],[1e308,1e308],1),([1e-300,0],[0,1e-300],0),([3,4],[-3,-4],-1)])
def test_scaled_cosine_handles_extreme_norms(x,y,result):
    response=c.get('/math/cosine-similarity',params=[('x',v) for v in x]+[('y',v) for v in y])
    assert response.status_code==200 and response.json()['result']==pytest.approx(result)

@pytest.mark.parametrize('x,y',[([0],[1]),([1],[0]),([1,2],[1]),(['inf'],[1]),([1]*1001,[1]*1001)])
def test_invalid_vectors_have_controlled_errors(x,y):
    assert c.get('/math/cosine-similarity',params=[('x',v) for v in x]+[('y',v) for v in y]).status_code==422
