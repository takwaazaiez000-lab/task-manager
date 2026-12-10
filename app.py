import os
import threading
from flask import abort
from flask import Flask, render_template, request, redirect, url_for
from task_manager import get_connection, init_db
from datetime import date
app = Flask(__name__)
init_db()

@app.route("/")
def index():
    show = request.args.get("show", "all")
    sort_by = request.args.get("sort", "id")

    query = "SELECT * FROM tasks"
    if show == "pending":
        query += " WHERE done = 0"
    elif show == "done":
        query += " WHERE done = 1"
    query += " ORDER BY due IS NULL, due" if sort_by == "due" else " ORDER BY id"

    with get_connection() as conn:
        tasks = conn.execute(query).fetchall()
        return render_template(
        "index.html", tasks=tasks, show=show, sort_by=sort_by,
        today=date.today().isoformat(),
    )

@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    due = request.form.get("due") or None
    if title:
        with get_connection() as conn:
            conn.execute("INSERT INTO tasks (title, due) VALUES (?, ?)", (title, due))
    return redirect(url_for("index"))

@app.route("/complete/<int:task_id>", methods=["POST"])
def complete(task_id):
    with get_connection() as conn:
        conn.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
    return redirect(url_for("index"))

@app.route("/delete/<int:task_id>", methods=["POST"])
def delete(task_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return redirect(url_for("index"))
@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit(task_id):
    with get_connection() as conn:
        task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if task is None:
        return redirect(url_for("index"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        due = request.form.get("due") or None
        if title:
            with get_connection() as conn:
                conn.execute(
                    "UPDATE tasks SET title = ?, due = ? WHERE id = ?",
                    (title, due, task_id),
                )
        return redirect(url_for("index"))

    return render_template("edit.html", task=task)
@app.route("/shutdown", methods=["POST"])
def shutdown():
    if request.remote_addr not in ("127.0.0.1", "::1"):
        abort(403)
    threading.Timer(1, os._exit, args=[0]).start()
    return render_template("bye.html")

if __name__ == "__main__":
    app.run(debug=True)