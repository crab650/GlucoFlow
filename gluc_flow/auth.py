from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db
from .security import validate_csrf
from .i18n import translate


bp = Blueprint("auth", __name__, url_prefix="/auth")


def has_users() -> bool:
    return get_db().execute("SELECT 1 FROM users LIMIT 1").fetchone() is not None


@bp.route("/setup", methods=("GET", "POST"))
def setup():
    if has_users():
        return redirect(url_for("auth.login"))
    if request.method == "POST":
        validate_csrf()
        display_name = request.form.get("display_name", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not display_name or not username or len(password) < 8:
            flash(translate("setup_error"), "error")
        else:
            db = get_db()
            db.execute(
                "INSERT INTO users (display_name, username, password_hash) VALUES (?, ?, ?)",
                (display_name, username, generate_password_hash(password)),
            )
            db.commit()
            flash(translate("setup_success"), "success")
            return redirect(url_for("auth.login"))
    return render_template("auth/setup.html")


@bp.route("/login", methods=("GET", "POST"))
def login():
    if not has_users():
        return redirect(url_for("auth.setup"))
    if request.method == "POST":
        validate_csrf()
        username = request.form.get("username", "").strip()
        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        if user is None or not check_password_hash(
            user["password_hash"], request.form.get("password", "")
        ):
            flash(translate("login_error"), "error")
        else:
            session.clear()
            session["user_id"] = user["id"]
            session["display_name"] = user["display_name"]
            return redirect(url_for("web.dashboard"))
    return render_template("auth/login.html")


@bp.post("/logout")
def logout():
    validate_csrf()
    session.clear()
    return redirect(url_for("auth.login"))
