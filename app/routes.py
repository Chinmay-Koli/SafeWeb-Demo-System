from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from .db import get_db


bp = Blueprint("main", __name__)
SUPPORTED_MODES = {"secure", "demo"}


def get_security_mode():
    return session.get("security_mode", "secure")


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if "user_id" not in session:
            return redirect(url_for("main.login"))
        return view(**kwargs)

    return wrapped_view


@bp.route("/")
def index():
    return redirect(url_for("main.dashboard"))


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        db = get_db()
        # Security improvement:
        # Parameterized SQL keeps untrusted input separate from query structure.
        # Even if someone submits SQL-like text, SQLite treats it as data.
        user = db.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid username or password.", "error")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash("Welcome back!", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


@bp.route("/dashboard")
@login_required
def dashboard():
    comments = get_db().execute(
        """
        SELECT comments.content, comments.created_at, users.username
        FROM comments
        JOIN users ON users.id = comments.user_id
        ORDER BY comments.created_at DESC, comments.id DESC
        """
    ).fetchall()
    sample_inputs = {
        "sql_injection": {
            "input": "' OR '1'='1",
            "unsafe_query": "SELECT id, username, password_hash FROM users WHERE username = '' OR '1'='1'",
            "safe_query": "SELECT id, username, password_hash FROM users WHERE username = ?",
        },
        "xss": {
            "input": "<script>alert('XSS')</script>",
            "unsafe_render": "{{ comment|safe }}",
            "safe_render": "{{ comment }}",
        },
    }
    return render_template(
        "dashboard.html",
        comments=comments,
        security_mode=get_security_mode(),
        sample_inputs=sample_inputs,
    )


@bp.route("/comments/add", methods=("POST",))
@login_required
def add_comment():
    content = request.form.get("content", "").strip()

    if not content:
        flash("Comment cannot be empty.", "error")
        return redirect(url_for("main.dashboard"))

    db = get_db()
    # Security improvement:
    # The app stores the raw text and relies on safe template rendering later.
    # Because the dashboard does not mark the content as safe HTML, script tags
    # are shown as text instead of executing in the browser.
    db.execute(
        "INSERT INTO comments (user_id, content) VALUES (?, ?)",
        (session["user_id"], content),
    )
    db.commit()

    flash("Comment posted successfully.", "success")
    return redirect(url_for("main.dashboard"))


@bp.route("/logout")
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("main.login"))


@bp.route("/mode/<mode>", methods=("POST",))
@login_required
def switch_mode(mode):
    if mode not in SUPPORTED_MODES:
        flash("Unknown mode selected.", "error")
        return redirect(url_for("main.dashboard"))

    session["security_mode"] = mode
    if mode == "secure":
        flash("Secure Mode enabled. The app is showing the protected implementation.", "success")
    else:
        flash("Demo Mode enabled. The UI explains common attack patterns without enabling them.", "success")
    return redirect(url_for("main.dashboard"))
