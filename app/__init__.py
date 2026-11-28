from flask import Flask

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

    return app
