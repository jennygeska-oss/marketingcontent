import re

from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import User
from app.security import token_required

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def error(code, message, status):
    return jsonify({"code": code, "message": message}), status


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("invalid_request", "Request body must be a JSON object.", 400)

    email = data.get("email")
    password = data.get("password")
    if not isinstance(email, str) or not isinstance(password, str):
        return error("missing_fields", "email and password are required.", 400)

    email = email.strip().lower()
    if not email or len(email) > 255 or not EMAIL_RE.match(email):
        return error("invalid_email", "email must be a valid address of at most 255 characters.", 400)
    if not 8 <= len(password) <= 128:
        return error("invalid_password", "password must be 8-128 characters.", 400)

    if User.query.filter_by(email=email).first():
        return error("email_taken", "email is already registered.", 409)

    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error("email_taken", "email is already registered.", 409)

    return jsonify(user.to_dict()), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("invalid_request", "Request body must be a JSON object.", 400)

    email = data.get("email")
    password = data.get("password")
    if not isinstance(email, str) or not isinstance(password, str):
        return error("missing_fields", "email and password are required.", 400)

    email = email.strip().lower()

    user = User.query.filter_by(email=email).first()
    if user is None or not user.check_password(password):
        return error("invalid_credentials", "Invalid email or password.", 401)

    lifetime = current_app.config["JWT_ACCESS_TOKEN_EXPIRES_MINUTES"]
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=lifetime),
    }
    token = jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")
    return jsonify({"access_token": token}), 200


@auth_bp.get("/me")
@token_required
def me():
    user = db.session.get(User, g.user_id)
    if user is None:
        return error("invalid_token", "User no longer exists.", 401)
    return jsonify(user.to_dict()), 200


@auth_bp.patch("/me")
@token_required
def update_me():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return error("invalid_request", "Request body must be a non-empty JSON object.", 400)

    extra = set(data) - {"email"}
    if extra:
        return error("invalid_fields", "Only email can be updated.", 400)

    email = data.get("email")
    if not isinstance(email, str):
        return error("missing_fields", "email is required.", 400)

    email = email.strip().lower()
    if not email or len(email) > 255 or not EMAIL_RE.match(email):
        return error("invalid_email", "email must be a valid address of at most 255 characters.", 400)

    user = db.session.get(User, g.user_id)
    if user is None:
        return error("invalid_token", "User no longer exists.", 401)

    existing = User.query.filter_by(email=email).first()
    if existing and existing.id != g.user_id:
        return error("email_taken", "email is already registered.", 409)

    user.email = email
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error("email_taken", "email is already registered.", 409)
    return jsonify(user.to_dict()), 200