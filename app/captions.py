from flask import Blueprint, g, jsonify, request

from app.auth import token_required
from app.extensions import db
from app.models import Caption

captions_bp = Blueprint("captions", __name__, url_prefix="/captions")

EDITABLE_FIELDS = ("hook", "caption_text", "platform")


def caption_to_dict(caption):
    return {
        "id": caption.id,
        "user_id": caption.user_id,
        "hook": caption.hook,
        "caption_text": caption.caption_text,
        "platform": caption.platform,
        "created_at": caption.created_at.isoformat(),
        "updated_at": caption.updated_at.isoformat(),
    }


def get_own_caption(caption_id):
    """Ownership check: only return the caption if it belongs to the logged-in user.

    A caption that belongs to someone else is treated exactly like one that
    doesn't exist (404), so other users can't learn which caption IDs exist.
    """
    caption = db.session.get(Caption, caption_id)
    if caption is None or caption.user_id != g.current_user.id:
        return None
    return caption


NOT_FOUND = ({"error": "Caption not found"}, 404)


@captions_bp.post("")
@token_required
def create_caption():
    data = request.get_json(silent=True) or {}
    hook = (data.get("hook") or "").strip()
    caption_text = (data.get("caption_text") or "").strip()

    if not hook or not caption_text:
        return jsonify({"error": "hook and caption_text are required"}), 400

    caption = Caption(
        user_id=g.current_user.id,  # owner always comes from the token, never the request body
        hook=hook,
        caption_text=caption_text,
        platform=(data.get("platform") or None),
    )
    db.session.add(caption)
    db.session.commit()
    return jsonify(caption_to_dict(caption)), 201


@captions_bp.get("")
@token_required
def list_captions():
    captions = (
        Caption.query.filter_by(user_id=g.current_user.id)
        .order_by(Caption.created_at.desc())
        .all()
    )
    return jsonify([caption_to_dict(c) for c in captions]), 200


@captions_bp.get("/<int:caption_id>")
@token_required
def get_caption(caption_id):
    caption = get_own_caption(caption_id)
    if caption is None:
        return jsonify(NOT_FOUND[0]), NOT_FOUND[1]
    return jsonify(caption_to_dict(caption)), 200


@captions_bp.patch("/<int:caption_id>")
@token_required
def update_caption(caption_id):
    caption = get_own_caption(caption_id)
    if caption is None:
        return jsonify(NOT_FOUND[0]), NOT_FOUND[1]

    data = request.get_json(silent=True) or {}
    for field in EDITABLE_FIELDS:
        if field in data:
            setattr(caption, field, data[field])
    if not caption.hook or not caption.caption_text:
        db.session.rollback()
        return jsonify({"error": "hook and caption_text cannot be empty"}), 400

    db.session.commit()
    return jsonify(caption_to_dict(caption)), 200


@captions_bp.delete("/<int:caption_id>")
@token_required
def delete_caption(caption_id):
    caption = get_own_caption(caption_id)
    if caption is None:
        return jsonify(NOT_FOUND[0]), NOT_FOUND[1]

    db.session.delete(caption)
    db.session.commit()
    return "", 204
