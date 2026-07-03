#!/usr/bin/env python3
"""Reset the database (use after switching SECURE_MODE)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.database import reset_db

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        reset_db(app)
    mode = "SECURE" if app.config["SECURE_MODE"] else "VULNERABLE"
    print(f"Database reset in {mode} mode.")
    print("Test accounts: admin/admin123, student/student123")
