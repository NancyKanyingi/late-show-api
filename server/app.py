from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

db = SQLAlchemy()
migrate = Migrate()


from models import Episode, Guest, Appearance

def create_app(test_config=None):
    
    app = Flask(__name__)

    # ---------- CONFIG ----------
    base_dir = os.path.abspath(os.path.dirname(__file__))
    db_path = "sqlite:///" + os.path.join(base_dir, "app.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = db_path
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    # initialize DB + Migrations correctly
    db.init_app(app)
    migrate.init_app(app, db)


    # ---------- ROUTES ----------
    @app.route("/")
    def index():
        return "<h1>Podcast API — running</h1>"

    @app.route("/episodes", methods=["GET"])
    def get_episodes():
        episodes = Episode.query.all()
        return jsonify([e.to_dict() for e in episodes]), 200

    @app.route("/episodes/<int:id>", methods=["GET"])
    def get_episode(id):
        e = Episode.query.get(id)
        if not e:
            return jsonify({"error": "Episode not found"}), 404
        return jsonify(e.to_dict(with_appearances=True)), 200

    @app.route("/episodes/<int:id>", methods=["DELETE"])
    def delete_episode(id):
        e = Episode.query.get(id)
        if not e:
            return jsonify({"error": "Episode not found"}), 404
        db.session.delete(e)
        db.session.commit()
        return "", 204

    @app.route("/guests", methods=["GET"])
    def get_guests():
        guests = Guest.query.all()
        return jsonify([g.to_dict() for g in guests]), 200

    @app.route("/appearances", methods=["POST"])
    def create_appearance():
        data = request.get_json() or {}
        rating = data.get("rating")
        episode_id = data.get("episode_id")
        guest_id = data.get("guest_id")

        errors = []
        if rating is None:
            errors.append("rating is required")
        if episode_id is None:
            errors.append("episode_id is required")
        if guest_id is None:
            errors.append("guest_id is required")

        if errors:
            return jsonify({"errors": errors}), 400

        episode = Episode.query.get(episode_id)
        guest = Guest.query.get(guest_id)
        if not episode:
            return jsonify({"errors": [f"Episode {episode_id} not found"]}), 400
        if not guest:
            return jsonify({"errors": [f"Guest {guest_id} not found"]}), 400

        try:
            appearance = Appearance(rating=rating, episode=episode, guest=guest)
            db.session.add(appearance)
            db.session.commit()
        except:
            db.session.rollback()
            return jsonify({"errors": ["validation errors"]}), 400

        return jsonify(appearance.to_dict(with_episode=True, with_guest=True)), 201

    return app

    app = create_app()


if __name__ == "__main__":
    app.run(port=5555, debug=True)
