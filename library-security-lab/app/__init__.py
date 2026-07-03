"""Library Security Lab - Flask application factory."""

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

from app.database import init_db
from app.routes import auth, books, main


def create_app() -> Flask:
    load_dotenv()

    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config["SECURE_MODE"] = os.getenv("SECURE_MODE", "false").lower() == "true"
    app.config["DATABASE"] = str(Path(__file__).parent.parent / "instance" / "library.db")

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    init_db(app)

    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(books.bp)

    return app
