from sqlalchemy.orm import validates

from datetime import datetime
from app import db  



class Episode(db.Model):
    __tablename__ = "episodes"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String, nullable=False)
    number = db.Column(db.Integer, nullable=False)

    appearances = db.relationship(
        "Appearance",
        back_populates="episode",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )

    def to_dict(self, with_appearances=False):
        d = {
            "id": self.id,
            "date": self.date,
            "number": self.number
        }
        if with_appearances:
            d["appearances"] = [a.to_dict(with_guest=True, include_episode_id=True) for a in self.appearances]
        return d


class Guest(db.Model):
    __tablename__ = "guests"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    occupation = db.Column(db.String, nullable=False)

    appearances = db.relationship(
        "Appearance",
        back_populates="guest",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "occupation": self.occupation
        }


class Appearance(db.Model):
    __tablename__ = "appearances"

    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)

    episode_id = db.Column(db.Integer, db.ForeignKey("episodes.id"), nullable=False)
    guest_id = db.Column(db.Integer, db.ForeignKey("guests.id"), nullable=False)

    episode = db.relationship("Episode", back_populates="appearances")
    guest = db.relationship("Guest", back_populates="appearances")

    @validates("rating")
    def validate_rating(self, key, value):
        if value is None:
            raise ValueError("rating required")
        try:
            ivalue = int(value)
        except (TypeError, ValueError):
            raise ValueError("rating must be an integer")
        if ivalue < 1 or ivalue > 5:
            raise ValueError("rating must be between 1 and 5")
        return ivalue

    def to_dict(self, with_guest=False, with_episode=False, include_episode_id=False):
        d = {
            "id": self.id,
            "rating": self.rating,
            "guest_id": self.guest_id,
            "episode_id": self.episode_id
        }
        if with_guest:
            d["guest"] = self.guest.to_dict()
        if with_episode:
        
            d["episode"] = {
                "id": self.episode.id,
                "date": self.episode.date,
                "number": self.episode.number
            }
        if include_episode_id:
            d["episode_id"] = self.episode_id
        return d
