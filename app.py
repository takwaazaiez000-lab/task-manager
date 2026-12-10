from datetime import date
from flask import Flask, render_template, request, redirect, url_for
from task_manager import get_connection, init_db

app = Flask(__name__)
init_db()

PRIORITIES = ("low", "medium", "high")

def clean_priority(value):
    return value if value in PRIORITIES else "medium"
def escape_like(text):
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

@app.route("/")
@app.route("/")
def index():
    show = request.args.get("show", "all")
    sort_by = request.args.get("sort", "id")
    q = request.args.get("q", "").strip()

    conditions = []
    params = []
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
        query += (" ORDER BY CASE lower(priority) WHEN 'high' THEN 1 "
                  "WHEN 'medium' THEN 2 ELSE 3 END, id")
    else:
        query += " ORDER BY id"

    with get_connection() as conn:
        tasks = conn.execute(query, params).fetchall()

    return render_template(
        "index.html", tasks=tasks, show=show, sort_by=sort_by, q=q,
        today=date.today().isoformat(),
    )
@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    due = request.form.get("due") or None
    priority = clean_priority(request.form.get("priority"))
    if title:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO tasks (title, due, priority) VALUES (?, ?, ?)",
                (title, due, priority),
            )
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
        priority = clean_priority(request.form.get("priority"))
        if title:
            with get_connection() as conn:
                conn.execute(
                    "UPDATE tasks SET title = ?, due = ?, priority = ? WHERE id = ?",
                    (title, due, priority, task_id),
                )
        return redirect(url_for("index"))

    return render_template("edit.html", task=task)

if __name__ == "__main__":
    app.run()