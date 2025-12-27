import json
from app import app


def test_generate_endpoint_clamps_count():
    client = app.test_client()
    resp = client.post('/generate', data=json.dumps({'theme': 'space', 'genre': 'ambient', 'count': 50}), content_type='application/json')
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'names' in data
    assert len(data['names']) <= 20


def test_generate_requires_theme_or_genre():
    client = app.test_client()
    resp = client.post('/generate', data=json.dumps({'count': 5}), content_type='application/json')
    assert resp.status_code == 400
    data = resp.get_json()
    assert data.get('error')
