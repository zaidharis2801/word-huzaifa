"""SQLite database helpers."""

import sqlite3
from pathlib import Path
from typing import Any

from flask import Flask, current_app, g


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_: Any = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app: Flask) -> None:
    app.teardown_appcontext(close_db)

    with app.app_context():
        db = get_db()
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'member',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                isbn TEXT,
                owner_id INTEGER,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (owner_id) REFERENCES users (id)
            );
            """
        )
        db.commit()

        cursor = db.execute("SELECT COUNT(*) AS count FROM users")
        if cursor.fetchone()["count"] == 0:
            from app.security import hash_password

            db.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ("admin", hash_password("admin123"), "admin"),
            )
            db.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ("student", hash_password("student123"), "member"),
            )
            db.execute(
                """
                INSERT INTO books (title, author, isbn, owner_id, notes)
                VALUES
                    ('The Art of Exploitation', 'Jon Erickson', '978-1593271442', 1, 'Security reference'),
                    ('Web Application Hacker Handbook', 'Dafydd Stuttard', '978-1118026472', 1, 'Web pentest'),
                    ('Clean Code', 'Robert Martin', '978-0132350884', 2, 'Assigned reading')
                """
            )
            db.commit()


def reset_db(app: Flask) -> None:
    """Drop and recreate database. Used when switching SECURE_MODE."""
    with app.app_context():
        close_db()

    db_path = Path(app.config["DATABASE"])
    for suffix in ("", "-wal", "-shm"):
        candidate = Path(str(db_path) + suffix) if suffix else db_path
        if candidate.exists():
            candidate.unlink()

    with app.app_context():
        db = sqlite3.connect(app.config["DATABASE"])
        db.row_factory = sqlite3.Row
        g.db = db
        db.executescript(
            """
            DROP TABLE IF EXISTS books;
            DROP TABLE IF EXISTS users;
            """
        )
        db.commit()
        close_db()

    with app.app_context():
        db = get_db()
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'member',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                isbn TEXT,
                owner_id INTEGER,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (owner_id) REFERENCES users (id)
            );
            """
        )
        from app.security import hash_password

        db.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", hash_password("admin123"), "admin"),
        )
        db.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("student", hash_password("student123"), "member"),
        )
        db.execute(
            """
            INSERT INTO books (title, author, isbn, owner_id, notes)
            VALUES
                ('The Art of Exploitation', 'Jon Erickson', '978-1593271442', 1, 'Security reference'),
                ('Web Application Hacker Handbook', 'Dafydd Stuttard', '978-1118026472', 1, 'Web pentest'),
                ('Clean Code', 'Robert Martin', '978-0132350884', 2, 'Assigned reading')
            """
        )
        db.commit()
