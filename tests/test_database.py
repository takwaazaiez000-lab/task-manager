import sqlite3
import pytest
import task_manager
from task_manager import (
    add_task, complete_task, edit_task, delete_task, ask_due_date, get_connection,
)

def all_tasks():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()

def test_add_task_uses_defaults():
    add_task("Study Python")
    tasks = all_tasks()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Study Python"
    assert tasks[0]["done"] == 0
    assert tasks[0]["due"] is None
    assert tasks[0]["priority"] == "medium"

def test_add_task_with_due_date():
    add_task("Exam", "2026-12-25")
    assert all_tasks()[0]["due"] == "2026-12-25"

def test_complete_task():
    add_task("Task")
    complete_task(1)
    assert all_tasks()[0]["done"] == 1

def test_complete_missing_task_says_not_found(capsys):
    complete_task(999)
    assert "not found" in capsys.readouterr().out.lower()

def test_edit_task():
    add_task("Old title")
    edit_task(1, "New title")
    assert all_tasks()[0]["title"] == "New title"

def test_delete_task():
    add_task("A")
    add_task("B")
    delete_task(1)
    tasks = all_tasks()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "B"

def test_init_db_twice_keeps_data():
    add_task("Keep me")
    task_manager.init_db()
    assert len(all_tasks()) == 1

def test_migration_adds_priority_to_old_database(tmp_path, monkeypatch):
    old_db = str(tmp_path / "old.db")
    monkeypatch.setattr(task_manager, "DB", old_db)
    conn = sqlite3.connect(old_db)
    conn.execute(
        "CREATE TABLE tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0, due TEXT)"
    )
    conn.execute("INSERT INTO tasks (title) VALUES ('old task')")
    conn.commit()
    conn.close()

    task_manager.init_db()

    task = all_tasks()[0]
    assert task["title"] == "old task"
    assert task["priority"] == "medium"

@pytest.mark.parametrize("typed, expected", [
    ("2026-12-25", "2026-12-25"),
    ("", None),
    ("tomorrow", None),
    ("2026-13-45", None),
])
def test_ask_due_date(monkeypatch, typed, expected):
    monkeypatch.setattr("builtins.input", lambda _: typed)
    assert ask_due_date() == expected