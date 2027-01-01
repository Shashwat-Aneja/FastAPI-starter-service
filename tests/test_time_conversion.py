from fastapi.testclient import TestClient
from main import app

def test_known_instant_is_converted_without_reading_wall_clock():
    response=TestClient(app).get('/time/convert',params={'instant':'2026-11-26T00:00:00Z','name':'Asia/Kolkata'})
    assert response.status_code==200 and response.json()['current_time']=='2026-11-26T05:30:00+05:30'

def test_naive_or_unsupported_instants_fail_explicitly():
    client=TestClient(app)
    for value in ['2026-11-26T00:00:00','not-a-date','9999-12-31T23:59:59-23:00']:
        assert client.get('/time/convert',params={'instant':value,'name':'Asia/Kolkata'}).status_code==422


def test_conversion_rejects_invalid_numeric_offset_components():
    client = TestClient(app)
    for offset in ['+00:60', '+01:00:60', '-0060']:
        assert client.get('/time/convert', params={'instant': '2026-11-26T00:00:00'+offset}).status_code == 422
    for offset in ['+01:00', '+0100', '+01']:
        response = client.get('/time/convert', params={'instant': '2026-11-26T00:00:00'+offset})
        assert response.status_code == 200
        assert response.json()['current_time'] == '2026-11-25T23:00:00+00:00'


def test_negative_compact_offsets_keep_their_sign():
    client = TestClient(app)
    for suffix, expected in [("-03", "03:00:00"), ("-0330", "03:30:00"), ("-033015", "03:30:15")]:
        result = client.get("/time/convert", params={"instant": "2026-01-01T00:00:00" + suffix})
        assert result.json()["current_time"] == "2026-01-01T" + expected + "+00:00"
