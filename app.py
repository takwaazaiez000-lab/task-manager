
import os
from functools import wraps
from datetime import date

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from task_manager import get_connection, init_db


app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "dev-secret-key-change-later"
)

init_db()

PRIORITIES = ("low", "medium", "high")


def clean_priority(value):
    return value if value in PRIORITIES else "medium"


def escape_like(text):
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        with get_connection() as conn:
            existing_user = conn.execute(
                "SELECT id FROM users WHERE username = ?",
                (username,)
            ).fetchone()

            if existing_user:
                flash("Username already exists.")
                return redirect(url_for("register"))

            user_count = conn.execute(
                "SELECT COUNT(*) FROM users"
            ).fetchone()[0]

            password_hash = generate_password_hash(password)

            cursor = conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, password_hash)
            )

            if user_count == 0:
                conn.execute(
                    "UPDATE tasks SET user_id = ? WHERE user_id IS NULL",
                    (cursor.lastrowid,)
                )

        flash("Account created successfully! Please log in.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with get_connection() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE username = ?",
                (username,)
            ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]

            flash("Welcome back!")
            return redirect(url_for("index"))

        flash("Invalid username or password.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("login"))


@app.route("/")
@login_required
def index():
    show = request.args.get("show", "all")
    sort_by = request.args.get("sort", "id")
    q = request.args.get("q", "").strip()

    conditions = ["user_id = ?"]
    params = [session["user_id"]]

    if show == "pending":
        conditions.append("done = 0")
    elif show == "done":
        conditions.append("done = 1")

    if q:
        conditions.append("title LIKE ? ESCAPE '\\'")
        params.append(f"%{escape_like(q)}%")

    query = "SELECT * FROM tasks"

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    if sort_by == "due":
        query += " ORDER BY due IS NULL, due"
    elif sort_by == "priority":
        query += (
            " ORDER BY CASE lower(priority) "
            "WHEN 'high' THEN 1 "
            "WHEN 'medium' THEN 2 "
            "ELSE 3 END, id"
        )
    else:
        query += " ORDER BY id"

    with get_connection() as conn:
        tasks = conn.execute(query, params).fetchall()

    return render_template(
        "index.html",
        tasks=tasks,
        show=show,
        sort_by=sort_by,
        q=q,
        today=date.today().isoformat(),
    )


@app.route("/add", methods=["POST"])
@login_required
def add():
    title = request.form.get("title", "").strip()
    due = request.form.get("due") or None
    priority = clean_priority(request.form.get("priority"))

    if title:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO tasks (title, due, priority, user_id)
                VALUES (?, ?, ?, ?)
                """,
                (title, due, priority, session["user_id"])
            )

    return redirect(url_for("index"))


@app.route("/complete/<int:task_id>", methods=["POST"])
@login_required
def complete(task_id):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE tasks
            SET done = 1
            WHERE id = ? AND user_id = ?
            """,
            (task_id, session["user_id"])
        )

    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
@login_required
def delete(task_id):
    with get_connection() as conn:
        conn.execute(
            """
            DELETE FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, session["user_id"])
        )

    return redirect(url_for("index"))


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
@login_required
def edit(task_id):
    with get_connection() as conn:
        task = conn.execute(
            """
            SELECT * FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (task_id, session["user_id"])
        ).fetchone()

    if task is None:
        return redirect(url_for("index"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        due = request.form.get("due") or None
        priority = clean_priority(request.form.get("priority"))

        if title:
            with get_connection() as conn:
                conn.execute(
                    """
                    UPDATE tasks
                    SET title = ?, due = ?, priority = ?
                    WHERE id = ? AND user_id = ?
                    """,
                    (
                        title,
                        due,
                        priority,
                        task_id,
                        session["user_id"]
                    )
                )

        return redirect(url_for("index"))

    return render_template("edit.html", task=task)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
