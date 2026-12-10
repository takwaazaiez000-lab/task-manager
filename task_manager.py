import os
import sqlite3
from datetime import datetime

DB = os.environ.get(
    "TASKS_DB_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.db")
)
def get_connection():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        # Create users table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
        """)

        # Create tasks table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0,
                due TEXT,
                priority TEXT NOT NULL DEFAULT 'medium'
            )
        """)

        # Check existing task columns
        columns = [
            row["name"]
            for row in conn.execute("PRAGMA table_info(tasks)")
        ]

        # Add priority if it doesn't exist
        if "priority" not in columns:
            conn.execute("""
                ALTER TABLE tasks
                ADD COLUMN priority TEXT NOT NULL DEFAULT 'medium'
            """)

        # Add user_id if it doesn't exist
        if "user_id" not in columns:
            conn.execute("""
                ALTER TABLE tasks
                ADD COLUMN user_id INTEGER REFERENCES users(id)
            """)

def add_task(title, due=None):
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (title, due) VALUES (?, ?)", (title, due)
        )
        print(f"Added task #{cur.lastrowid}")

def list_tasks(show="all", sort_by="id"):
    query = "SELECT * FROM tasks"
    if show == "pending":
        query += " WHERE done = 0"
    elif show == "done":
        query += " WHERE done = 1"

    if sort_by == "due":
        query += " ORDER BY due IS NULL, due"
    else:
        query += " ORDER BY id"

    with get_connection() as conn:
        rows = conn.execute(query).fetchall()

    if not rows:
        print("No tasks to show.")
        return

    for r in rows:
        mark = "✔" if r["done"] else " "
        due_text = f" (due {r['due']})" if r["due"] else ""
        print(f"[{mark}] {r['id']}. {r['title']}{due_text}")
def complete_task(task_id):
    with get_connection() as conn:
        cur = conn.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
    print("Task completed." if cur.rowcount else "Task not found.")

def delete_task(task_id):
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    print("Task deleted." if cur.rowcount else "Task not found.")
def ask_id():
    try:
        return int(input("Task id: "))
    except ValueError:
        print("Please enter a number.")
        return None

def edit_task(task_id, new_title):
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE tasks SET title = ? WHERE id = ?", (new_title, task_id)
        )
    print("Task updated." if cur.rowcount else "Task not found.")
def ask_due_date():
    text = input("Due date (YYYY-MM-DD, or press Enter to skip): ").strip()
    if not text:
        return None
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return text
    except ValueError:
        print("Invalid date format, skipping due date.")
        return None
def ask_view():
    print("Show: 1. All  2. Pending  3. Done")
    show = {"1": "all", "2": "pending", "3": "done"}.get(input("Choose: ").strip(), "all")
    print("Sort by: 1. Id  2. Due date")
    sort_by = {"1": "id", "2": "due"}.get(input("Choose: ").strip(), "id")
    return show, sort_by

def main():
    init_db()
    while True:
        print("\n1. Add  2. List  3. Complete  4. Delete  5. Edit  6. Quit")
        choice = input("Choose: ").strip()
        if choice == "1":
            title = input("Title: ").strip()
            if title:
                add_task(title, ask_due_date())
            else:
                print("Title cannot be empty.")
        elif choice == "2":
            show, sort_by = ask_view()
            list_tasks(show, sort_by)
        elif choice == "3":
            task_id = ask_id()
            if task_id is not None:
                complete_task(task_id)
        elif choice == "4":
            task_id = ask_id()
            if task_id is not None:
                delete_task(task_id)
        elif choice == "5":
            task_id = ask_id()
            if task_id is not None:
                new_title = input("New title: ").strip()
                if new_title:
                    edit_task(task_id, new_title)
                else:
                    print("Title cannot be empty.")
        elif choice == "6":
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()