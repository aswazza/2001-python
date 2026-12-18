from datetime import datetime, timezone

from marshmallow import validate
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema

from config import db, ma, USE_SQLITE

TABLE_ARGS = None if USE_SQLITE else {"schema": "CW2"}

class Role(db.Model):
    __tablename__ = "Roles"
    __table_args__ = TABLE_ARGS

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(32), unique=True, nullable=False)
    profiles = db.relationship("Profile", back_populates="role")

class Profile(db.Model):
    __tablename__ = "Profiles"
    __table_args__ = TABLE_ARGS

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    first_name = db.Column(db.String(64), nullable=False)
    last_name = db.Column(db.String(64), nullable=False)
    location = db.Column(db.String(255), nullable=True)
    preferred_activity = db.Column(db.String(32), nullable=True)
    role_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "CW2.Roles.id" if not USE_SQLITE else "Roles.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    role = db.relationship("Role", back_populates="profiles")

class RoleSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Role
        load_instance = True
        sqla_session = db.session

class ProfileSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Profile
        load_instance = True
        sqla_session = db.session
        include_fk = True

    username = ma.String(required=True, validate=validate.Length(min=3, max=64))
    email = ma.Email(required=True)
    first_name = ma.String(required=True, validate=validate.Length(min=1, max=64))
    last_name = ma.String(required=True, validate=validate.Length(min=1, max=64))
    location = ma.String(validate=validate.Length(max=255))
    preferred_activity = ma.String(
        validate=validate.OneOf(["Hiking", "Walking", "Running", "Cycling"])
    )
    role_id = ma.Integer(required=True)

role_schema = RoleSchema()
roles_schema = RoleSchema(many=True)
profile_schema = ProfileSchema()
profiles_schema = ProfileSchema(many=True)