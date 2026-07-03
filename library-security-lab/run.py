#!/usr/bin/env python3
"""Run the Library Security Lab application."""

import os

from dotenv import load_dotenv

from app import create_app

load_dotenv()

app = create_app()

if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    secure = app.config["SECURE_MODE"]

    print("=" * 60)
    print("Library Security Lab")
    print(f"  Mode: {'SECURE' if secure else 'VULNERABLE (pentest target)'}")
    print(f"  URL:  http://{host}:{port}")
    print("  Test accounts: admin/admin123, student/student123")
    print("=" * 60)

    app.run(host=host, port=port, debug=debug)
