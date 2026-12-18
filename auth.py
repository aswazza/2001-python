import os

import requests
from flask import abort
from sqlalchemy import func

from models import Profile, profile_schema


AUTH_USERS_URL = "https://web.socem.plymouth.ac.uk/COMP2001/auth/api/users"


def login(credentials):
    email = credentials.get("email", "").strip()
    password = credentials.get("password", "")

    if not email or not password:
        abort(400, "Email and password are required")

    try:
        response = requests.post(
            AUTH_USERS_URL,
            json={"email": email, "password": password},
            timeout=float(os.getenv("AUTH_TIMEOUT_SECONDS", "10")),
        )
    except requests.RequestException:
        abort(502, "Authenticator API unavailable")

    if response.status_code != 200:
        abort(401, "Authentication failed")

    try:
        authenticated = response.json()
    except requests.JSONDecodeError:
        abort(502, "Authenticator API returned invalid JSON")

    username = authenticated.get("username") or authenticated.get("user")
    if not isinstance(username, str) or not username.strip():
        abort(502, "Authenticator API did not return a username")

    profile = Profile.query.filter(
        func.lower(Profile.username) == username.strip().lower()
    ).one_or_none()

    if profile is None:
        abort(404, "No Trail App profile exists for this account")

    result = profile_schema.dump(profile)
    result["role"] = profile.role.name
    return result, 200
