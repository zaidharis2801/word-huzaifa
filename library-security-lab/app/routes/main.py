from flask import Blueprint, render_template, session

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    return render_template("index.html", user=session.get("username"))


@bp.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return render_template("login.html", error="Please log in first."), 401
    return render_template(
        "dashboard.html",
        username=session.get("username"),
        role=session.get("role"),
        secure_mode=session.get("secure_mode"),
    )
