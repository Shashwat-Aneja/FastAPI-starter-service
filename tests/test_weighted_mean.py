import pytest
from fastapi.testclient import TestClient
from main import app
client=TestClient(app)

def query(values,weights):return [('values',v) for v in values]+[('weights',w) for w in weights]

def test_weighted_mean_avoids_overflowing_products_and_weight_sums():
    assert client.get('/math/weighted-mean',params=query([10,20],[1,3])).json()['result']==17.5
    assert client.get('/math/weighted-mean',params=query([1e308,1e308],[1e308,1e308])).json()['result']==1e308

@pytest.mark.parametrize('weights',[[0,0],[-1,1],[1]])
def test_invalid_weights_are_rejected(weights):
    assert client.get('/math/weighted-mean',params=query([10,20],weights)).status_code==422
