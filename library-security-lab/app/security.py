"""Security helpers with vulnerable and secure implementations."""

import bcrypt
from flask import current_app


def hash_password(password: str) -> str:
    if current_app.config["SECURE_MODE"]:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    return password


def verify_password(stored: str, provided: str) -> bool:
    if current_app.config["SECURE_MODE"]:
        try:
            return bcrypt.checkpw(provided.encode(), stored.encode())
        except ValueError:
            return False
    return stored == provided


def authenticate_user(username: str, password: str) -> dict | None:
    from app.database import get_db

    db = get_db()

    if current_app.config["SECURE_MODE"]:
        cursor = db.execute(
            "SELECT id, username, password, role FROM users WHERE username = ?",
            (username,),
        )
        row = cursor.fetchone()
        if row and verify_password(row["password"], password):
            return dict(row)
        return None

    # VULNERABLE: SQL injection via string concatenation (intentional for PNT assignment)
    query = (
        "SELECT id, username, password, role FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )
    try:
        cursor = db.execute(query)
        row = cursor.fetchone()
        return dict(row) if row else None
    except Exception:
        return None


def search_books(query: str) -> list[dict]:
    from app.database import get_db

    db = get_db()

    if current_app.config["SECURE_MODE"]:
        cursor = db.execute(
            """
            SELECT books.*, users.username AS owner_name
            FROM books
            LEFT JOIN users ON books.owner_id = users.id
            WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ?
            """,
            (f"%{query}%", f"%{query}%", f"%{query}%"),
        )
        return [dict(row) for row in cursor.fetchall()]

    # VULNERABLE: reflected XSS in search results (intentional for reports)
    try:
        cursor = db.execute(
            f"""
            SELECT books.*, users.username AS owner_name
            FROM books
            LEFT JOIN users ON books.owner_id = users.id
            WHERE title LIKE '%{query}%'
               OR author LIKE '%{query}%'
               OR isbn LIKE '%{query}%'
            """
        )
        return [dict(row) for row in cursor.fetchall()]
    except Exception:
        return []
