from flask import Flask

from app.extensions import db, migrate
from config import config


def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    uri = app.config.get("SQLALCHEMY_DATABASE_URI") or ""
    if "://" not in uri:
        # Explain the problem without printing the URL (it contains a password)
        raise RuntimeError(
            "DATABASE_URL is missing or not a valid database URL "
            f"({'empty' if not uri else 'set, but not a URL'}). "
            "Set it to a postgresql:// connection string."
        )

    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so Flask-Migrate can see them
    from app import models  # noqa: F401

    # Import and register the blueprint while create_app() runs
    from app.blueprints import main_bp
    app.register_blueprint(main_bp)

    from app.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.captions import captions_bp
    app.register_blueprint(captions_bp)

    return app
