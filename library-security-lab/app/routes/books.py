from flask import Blueprint, redirect, render_template, request, session, url_for

from app.database import get_db
from app.security import search_books

bp = Blueprint("books", __name__, url_prefix="/books")


def _require_login():
    if "user_id" not in session:
        return render_template("login.html", error="Please log in to manage books."), 401
    return None


@bp.route("/")
def list_books():
    auth_response = _require_login()
    if auth_response:
        return auth_response

    query = request.args.get("q", "")
    db = get_db()

    if query:
        books = search_books(query)
        return render_template(
            "books.html",
            books=books,
            query=query,
            search_mode=True,
            secure_mode=session.get("secure_mode"),
        )

    cursor = db.execute(
        """
        SELECT books.*, users.username AS owner_name
        FROM books
        LEFT JOIN users ON books.owner_id = users.id
        ORDER BY books.created_at DESC
        """
    )
    books = [dict(row) for row in cursor.fetchall()]
    return render_template(
        "books.html",
        books=books,
        query="",
        search_mode=False,
        secure_mode=session.get("secure_mode"),
    )


@bp.route("/add", methods=["GET", "POST"])
def add_book():
    auth_response = _require_login()
    if auth_response:
        return auth_response

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        isbn = request.form.get("isbn", "").strip()
        notes = request.form.get("notes", "").strip()

        if not title or not author:
            return render_template("add_book.html", error="Title and author are required.")

        db = get_db()
        db.execute(
            """
            INSERT INTO books (title, author, isbn, owner_id, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (title, author, isbn, session["user_id"], notes),
        )
        db.commit()
        return redirect(url_for("books.list_books"))

    return render_template("add_book.html")
