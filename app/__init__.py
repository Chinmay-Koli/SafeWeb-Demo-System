from pathlib import Path

from flask import Flask

from .db import close_db, init_db


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev-secret-key",
        DATABASE=Path(app.instance_path) / "portal.db",
    )

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    from .routes import bp

    app.register_blueprint(bp)
    app.teardown_appcontext(close_db)

    if not Path(app.config["DATABASE"]).exists():
        with app.app_context():
            init_db()

    return app
