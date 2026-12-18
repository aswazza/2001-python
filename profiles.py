from flask import abort, make_response
from marshmallow import ValidationError
from sqlalchemy import func, or_

from config import db
from models import Profile, Role, profile_schema, profiles_schema


def read_all():
    profiles = Profile.query.order_by(Profile.id).all()
    return profiles_schema.dump(profiles)


def read_one(profile_id):
    profile = db.session.get(Profile, profile_id)
    if profile is None:
        abort(404, f"Profile with ID {profile_id} not found")
    return profile_schema.dump(profile)


def create(profile):
    try:
        new_profile = profile_schema.load(profile, session=db.session)
    except ValidationError as error:
        abort(400, str(error))

    if Profile.query.filter(
        or_(
            func.lower(Profile.username) == new_profile.username.lower(),
            func.lower(Profile.email) == new_profile.email.lower(),
        )
    ).first():
        abort(409, "Username or email already exists")

    if db.session.get(Role, new_profile.role_id) is None:
        abort(400, "role_id does not reference an existing role")

    db.session.add(new_profile)
    db.session.commit()
    return profile_schema.dump(new_profile), 201


def update(profile_id, profile):
    existing = db.session.get(Profile, profile_id)
    if existing is None:
        abort(404, f"Profile with ID {profile_id} not found")

    try:
        updates = profile_schema.load(profile, session=db.session)
    except ValidationError as error:
        abort(400, str(error))

    conflicting = Profile.query.filter(
        Profile.id != profile_id,
        or_(
            func.lower(Profile.username) == updates.username.lower(),
            func.lower(Profile.email) == updates.email.lower(),
        ),
    ).first()
    if conflicting:
        abort(409, "Username or email already exists")

    if db.session.get(Role, updates.role_id) is None:
        abort(400, "role_id does not reference an existing role")

    existing.username = updates.username
    existing.email = updates.email
    existing.first_name = updates.first_name
    existing.last_name = updates.last_name
    existing.location = updates.location
    existing.preferred_activity = updates.preferred_activity
    existing.role_id = updates.role_id
    db.session.commit()
    return profile_schema.dump(existing), 200


def delete(profile_id):
    existing = db.session.get(Profile, profile_id)
    if existing is None:
        abort(404, f"Profile with ID {profile_id} not found")
    db.session.delete(existing)
    db.session.commit()
    return make_response("", 204)
