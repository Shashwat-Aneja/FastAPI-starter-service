import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)
def request(a,p):return client.get('/math/r2-score',params=[('actual',v) for v in a]+[('predicted',v) for v in p])
@pytest.mark.parametrize('a,p,expected',[([1,2,3],[1,2,3],1),([1,2,3],[2,2,2],0),([1,2,3],[3,2,1],-3),([-1e308,1e308],[0,0],0),([-1e-308,1e-308],[0,0],0)])
def test_r2_avoids_intermediate_range_errors_and_preserves_negative_scores(a,p,expected):
    response=request(a,p);assert response.status_code==200
    assert response.json()['result']==pytest.approx(expected,abs=1e-14)
@pytest.mark.parametrize('a,p',[([1],[1]),([1,1],[1,1]),([1,2],[1]),(['nan',1],[1,2]),([1]*1001,[1]*1001),([-1e-308,1e-308],[1e308,1e308])])
def test_undefined_invalid_or_unrepresentable_r2_returns_422(a,p):assert request(a,p).status_code==422
