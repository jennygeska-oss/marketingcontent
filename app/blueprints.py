from flask import Blueprint, jsonify

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return "Blueprint is registered"


@main_bp.route("/health", methods=["GET"])
def health():
    return jsonify(status="ok"), 200