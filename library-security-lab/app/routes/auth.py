from flask import Blueprint, current_app, redirect, render_template, request, session, url_for

from app.database import get_db
from app.security import authenticate_user, hash_password

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("register.html", error="Username and password are required.")

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hash_password(password)),
            )
            db.commit()
        except Exception:
            return render_template("register.html", error="Username already exists.")

        return redirect(url_for("auth.login", registered=1))

    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    registered = request.args.get("registered")
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = authenticate_user(username, password)
        if user:
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            session["secure_mode"] = current_app.config["SECURE_MODE"]
            return redirect(url_for("main.dashboard"))

        error = "Invalid username or password."

    return render_template("login.html", error=error, registered=registered)


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.index"))
