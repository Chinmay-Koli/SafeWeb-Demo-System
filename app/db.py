import sqlite3
from pathlib import Path

from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=MEMORY")
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    database_path = Path(current_app.config["DATABASE"])
    database_path.parent.mkdir(parents=True, exist_ok=True)

    db = sqlite3.connect(database_path)
    try:
        db.execute("PRAGMA journal_mode=MEMORY")
        schema_path = Path(current_app.root_path) / "schema.sql"
        with schema_path.open("r", encoding="utf-8") as schema_file:
            db.executescript(schema_file.read())

        existing_user = db.execute(
            "SELECT id FROM users WHERE username = ?",
            ("admin",),
        ).fetchone()

        if existing_user is None:
            db.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                ("admin", generate_password_hash("password123")),
            )
        db.commit()
    finally:
        db.close()
