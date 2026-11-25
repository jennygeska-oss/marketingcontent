from functools import wraps

import jwt
from flask import current_app, g, jsonify, request

from app.extensions import db
from app.models import User


def _unauthorized(code, message):
    return jsonify({"code": code, "message": message}), 401


def token_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        parts = request.headers.get("Authorization", "").split()
        if len(parts) != 2 or parts[0] != "Bearer":
            return _unauthorized("invalid_token", "Missing or malformed Authorization header.")

        try:
            claims = jwt.decode(
                parts[1],
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"],
                options={"require": ["exp", "sub"]},
            )
        except jwt.ExpiredSignatureError:
            return _unauthorized("token_expired", "Token has expired.")
        except jwt.InvalidTokenError:
            return _unauthorized("invalid_token", "Token is invalid.")

        try:
            g.user_id = int(claims["sub"])
        except (KeyError, ValueError):
            return _unauthorized("invalid_token", "Token is invalid.")

        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    @token_required
    def wrapper(*args, **kwargs):
        user = db.session.get(User, g.user_id)
        if user is None:
            return _unauthorized("invalid_token", "User no longer exists.")
        if user.role != "admin":
            return jsonify({"code": "forbidden", "message": "Admin access required."}), 403
        return view(*args, **kwargs)
    return wrapper
