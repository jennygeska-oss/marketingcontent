from flask import Blueprint, g, jsonify, request

from app.auth import error
from app.extensions import db
from app.models import Caption, User
from app.security import token_required

captions_bp = Blueprint("captions", __name__, url_prefix="/captions")

ALLOWED_FIELDS = {"hook", "body", "platform", "hashtags", "status"}


@captions_bp.post("")
@token_required
def create_caption():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return error("invalid_request", "Request body must be a non-empty JSON object.", 400)

    extra = set(data) - ALLOWED_FIELDS
    if extra:
        return error("invalid_fields", f"Unknown or read-only fields: {', '.join(sorted(extra))}.", 400)

    hook = data.get("hook")
    if not isinstance(hook, str) or not hook.strip() or len(hook.strip()) > 200:
        return error("invalid_hook", "hook is required and must be 1-200 characters.", 400)

    platform = data.get("platform")
    if not isinstance(platform, str) or platform.strip().lower() not in Caption.PLATFORMS:
        return error("invalid_platform", f"platform must be one of: {', '.join(Caption.PLATFORMS)}.", 400)

    body = data.get("body")
    if body is not None and (not isinstance(body, str) or len(body) > 2200):
        return error("invalid_body", "body must be text of at most 2,200 characters.", 400)

    hashtags = data.get("hashtags")
    if hashtags is not None and (not isinstance(hashtags, str) or len(hashtags) > 500):
        return error("invalid_hashtags", "hashtags must be text of at most 500 characters.", 400)

    status = data.get("status", "draft")
    if not isinstance(status, str) or status.strip().lower() not in Caption.STATUSES:
        return error("invalid_status", f"status must be one of: {', '.join(Caption.STATUSES)}.", 400)

    if db.session.get(User, g.user_id) is None:
        return error("invalid_token", "User no longer exists.", 401)

    caption = Caption(
        user_id=g.user_id,
        hook=hook.strip(),
        body=body,
        platform=platform.strip().lower(),
        hashtags=hashtags,
        status=status.strip().lower(),
    )
    db.session.add(caption)
    db.session.commit()

    return jsonify(caption.to_dict()), 201


@captions_bp.get("")
@token_required
def list_captions():
    captions = Caption.query.filter_by(user_id=g.user_id).all()
    return jsonify([caption.to_dict() for caption in captions]), 200


@captions_bp.get("/<int:caption_id>")
@token_required
def get_caption(caption_id):
    caption = Caption.query.filter_by(id=caption_id, user_id=g.user_id).first()
    if caption is None:
        return error("not_found", "Caption not found.", 404)
    return jsonify(caption.to_dict()), 200


@captions_bp.patch("/<int:caption_id>")
@token_required
def update_caption(caption_id):
    caption = Caption.query.filter_by(id=caption_id, user_id=g.user_id).first()
    if caption is None:
        return error("not_found", "Caption not found.", 404)

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return error("invalid_request", "Request body must be a non-empty JSON object.", 400)

    extra = set(data) - ALLOWED_FIELDS
    if extra:
        return error("invalid_fields", f"Unknown or read-only fields: {', '.join(sorted(extra))}.", 400)

    if "hook" in data:
        hook = data["hook"]
        if not isinstance(hook, str) or not hook.strip() or len(hook.strip()) > 200:
            return error("invalid_hook", "hook must be 1-200 characters.", 400)
        caption.hook = hook.strip()

    if "platform" in data:
        platform = data["platform"]
        if not isinstance(platform, str) or platform.strip().lower() not in Caption.PLATFORMS:
            return error("invalid_platform", f"platform must be one of: {', '.join(Caption.PLATFORMS)}.", 400)
        caption.platform = platform.strip().lower()

    if "body" in data:
        body = data["body"]
        if body is not None and (not isinstance(body, str) or len(body) > 2200):
            return error("invalid_body", "body must be text of at most 2,200 characters.", 400)
        caption.body = body

    if "hashtags" in data:
        hashtags = data["hashtags"]
        if hashtags is not None and (not isinstance(hashtags, str) or len(hashtags) > 500):
            return error("invalid_hashtags", "hashtags must be text of at most 500 characters.", 400)
        caption.hashtags = hashtags

    if "status" in data:
        status = data["status"]
        if not isinstance(status, str) or status.strip().lower() not in Caption.STATUSES:
            return error("invalid_status", f"status must be one of: {', '.join(Caption.STATUSES)}.", 400)
        caption.status = status.strip().lower()

    db.session.commit()
    return jsonify(caption.to_dict()), 200


@captions_bp.delete("/<int:caption_id>")
@token_required
def delete_caption(caption_id):
    caption = Caption.query.filter_by(id=caption_id, user_id=g.user_id).first()
    if caption is None:
        return error("not_found", "Caption not found.", 404)

    db.session.delete(caption)
    db.session.commit()
    return "", 204
