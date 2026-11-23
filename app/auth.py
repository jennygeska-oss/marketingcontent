import re

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import User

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
