import pytest
from models import Episode, Guest, Appearance
from app import db

def test_episode_guest_relationships(app, seeded_db):
    e = Episode.query.filter_by(number=1).first()
    assert e is not None
    assert e.appearances.count() == 1

    g = Guest.query.filter_by(name="Michael J. Fox").first()
    assert g is not None
    assert g.appearances.count() == 1

def test_rating_validation(app):
    e = Episode(date="x", number=99)
    g = Guest(name="Test", occupation="none")
    db.session.add_all([e, g])
    db.session.commit()
    a = Appearance(rating=5, episode=e, guest=g)
    db.session.add(a)
    db.session.commit()

    with pytest.raises(Exception):
        bad = Appearance(rating=6, episode=e, guest=g)
        db.session.add(bad)
        db.session.commit()

def test_cascade_delete(app, seeded_db):
    e = Episode.query.filter_by(number=1).first()
    # deleting episode should remove its appearances
    db.session.delete(e)
    db.session.commit()
    from models import Appearance
    assert Appearance.query.filter_by(episode_id=e.id).count() == 0
