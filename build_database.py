from config import app, db
from models import Profile, Role

with app.app_context():
    db.create_all()
    roles = {
        "Member": Role.query.filter_by(name="Member").one_or_none(),
        "Administrator": Role.query.filter_by(name="Administrator").one_or_none(),
    }
    if roles["Member"] is None:
        roles["Member"] = Role(name="Member")
    if roles["Administrator"] is None:
        roles["Administrator"] = Role(name="Administrator")
    db.session.add_all(roles.values())
    db.session.flush()

    sample_profiles = [
        ("Grace Hopper", "grace@plymouth.ac.uk", "Grace", "Hopper", "Plymouth", "Hiking"),
        ("Tim Berners-Lee", "tim@plymouth.ac.uk", "Tim", "Berners-Lee", "London", "Walking"),
        ("Ada Lovelace", "ada@plymouth.ac.uk", "Ada", "Lovelace", "Bath", "Cycling"),
    ]
    for username, email, first_name, last_name, location, activity in sample_profiles:
        if Profile.query.filter_by(username=username).one_or_none() is None:
            db.session.add(Profile(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                location=location,
                preferred_activity=activity,
                role_id=roles["Member"].id,
            ))
    db.session.commit()