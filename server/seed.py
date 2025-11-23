from app import create_app, db
from models import Episode, Guest, Appearance

app = create_app()
app.app_context().push()

def seed():
    db.drop_all()
    db.create_all()

    # Episodes
    e1 = Episode(date="1/11/99", number=1)
    e2 = Episode(date="1/12/99", number=2)

    # Guests
    g1 = Guest(name="Michael Jordan", occupation="actor")
    g2 = Guest(name="Kevin Hart", occupation="Comedian")
    g3 = Guest(name="Oprah Winfrey", occupation="talk show host")

    db.session.add_all([e1, e2, g1, g2, g3])
    db.session.commit()

    # Appearances
    a1 = Appearance(rating=4, episode=e1, guest=g1)
    a2 = Appearance(rating=5, episode=e2, guest=g3)
    db.session.add_all([a1, a2])
    db.session.commit()
    print("Seeded database.")

if __name__ == "__main__":
    seed()
