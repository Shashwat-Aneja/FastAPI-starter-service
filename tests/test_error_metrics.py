import math
import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

def request(actual,predicted):
    return client.get('/math/error-metrics',params=[('actual',v) for v in actual]+[('predicted',v) for v in predicted])

@pytest.mark.parametrize('actual,predicted,mae,rmse',[([1,2,3],[1,4,5],4/3,math.sqrt(8/3)),([4],[4],0,0),([1e-308,-1e-308],[0,0],1e-308,1e-308),([1e308,0,0,0],[-1e308,0,0,0],5e307,1e308),([-4,4],[0,0],4,4)])
def test_prediction_error_metrics_avoid_intermediate_range_failures(actual,predicted,mae,rmse):
    response=request(actual,predicted)
    assert response.status_code==200
    body=response.json();assert body['count']==len(actual) and body['operation']=='error_metrics'
    assert body['mae']==pytest.approx(mae,rel=1e-14,abs=0)
    assert body['rmse']==pytest.approx(rmse,rel=1e-14,abs=0)

@pytest.mark.parametrize('actual,predicted',[([1],[1,2]),(['nan'],[0]),([0],['inf']),([1]*1001,[0]*1001),([1e308],[-1e308]),([],[])])
def test_invalid_population_or_unrepresentable_metrics_return_422(actual,predicted):
    assert request(actual,predicted).status_code==422

def test_error_metrics_are_symmetric_in_input_order():
    a,b=[-3,7,0],[1,5,0]
    assert request(a,b).json()==request(b,a).json()
