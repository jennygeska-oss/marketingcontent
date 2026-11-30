from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from app.extensions import db, migrate
from config import config


def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so Flask-Migrate can detect them
    from app import models  # noqa: F401

    # Import and register the blueprint while create_app() runs
    from app.blueprints import main_bp
    app.register_blueprint(main_bp)

    from app.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.admin import admin_bp
    app.register_blueprint(admin_bp)

    from app.captions import captions_bp
    app.register_blueprint(captions_bp)

    from app.cli import register_cli
    register_cli(app)

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        code = (e.name or "error").lower().replace(" ", "_")
        return jsonify({"code": code, "message": e.description}), e.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(e):
        app.logger.exception("Unhandled error")
        return jsonify({"code": "internal_error", "message": "An unexpected error occurred."}), 500

    return app
