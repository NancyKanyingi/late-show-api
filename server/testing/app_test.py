import json
from models import Episode, Guest, Appearance
from app import db

def test_get_episodes(client, seeded_db):
    resp = client.get("/episodes")
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)
    assert any(ep["number"] == 1 for ep in data)

def test_get_episode_success(client, seeded_db):
    e = Episode.query.filter_by(number=1).first()
    resp = client.get(f"/episodes/{e.id}")
    assert resp.status_code == 200
    obj = resp.get_json()
    assert "appearances" in obj

def test_get_episode_not_found(client):
    resp = client.get("/episodes/9999")
    assert resp.status_code == 404
    assert resp.get_json() == {"error": "Episode not found"}

def test_delete_episode(client, seeded_db):
    e = Episode.query.first()
    resp = client.delete(f"/episodes/{e.id}")
    assert resp.status_code == 204
    resp2 = client.get(f"/episodes/{e.id}")
    assert resp2.status_code == 404

def test_get_guests(client, seeded_db):
    resp = client.get("/guests")
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)

def test_create_appearance_success(client, seeded_db):
    e = Episode.query.filter_by(number=2).first()
    g = Guest.query.filter_by(name="Michael J. Fox").first()
    payload = {"rating": 5, "episode_id": e.id, "guest_id": g.id}
    resp = client.post("/appearances", json=payload)
    assert resp.status_code == 201
    obj = resp.get_json()
    assert obj["rating"] == 5
    assert "episode" in obj and "guest" in obj

def test_create_appearance_validation_error(client, seeded_db):
    resp = client.post("/appearances", json={"rating": 0})
    assert resp.status_code == 400
    data = resp.get_json()
    assert "errors" in data
