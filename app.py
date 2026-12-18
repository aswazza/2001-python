import config
from config import db
from flask import render_template
from models import Profile, Role

app = config.connex_app
app.add_api(config.basedir / "swagger.yml")

with config.app.app_context():
    db.create_all()
    for role_name in ("Member", "Administrator"):
        if Role.query.filter_by(name=role_name).one_or_none() is None:
            db.session.add(Role(name=role_name))
    db.session.commit()

@config.app.route("/")
@config.app.route("/profiles")
def profiles_html():
    profiles = Profile.query.order_by(Profile.id).all()
    return render_template("home.html", profiles=profiles)

@config.app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)