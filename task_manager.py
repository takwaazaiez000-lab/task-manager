from datetime import datetime
import json
import os

FILE = "tasks.json"

def load_tasks():
    if not os.path.exists(FILE):
        return []
    with open(FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_tasks(tasks):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)

def add_task(tasks, title, due=None):
    new_id = max((t["id"] for t in tasks), default=0) + 1
    tasks.append({"id": new_id, "title": title, "done": False, "due": due})
    save_tasks(tasks)
    print(f"Added task #{new_id}")

def list_tasks(tasks):
    if not tasks:
        print("No tasks yet.")
        return
    for t in tasks:
        mark = "✔" if t["done"] else " "
        due = t.get("due")
        due_text = f" (due {due})" if due else ""
        print(f"[{mark}] {t['id']}. {t['title']}{due_text}")
def complete_task(tasks, task_id):
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = True
            save_tasks(tasks)
            print("Task completed.")
            return
    print("Task not found.")

def delete_task(tasks, task_id):
    remaining = [t for t in tasks if t["id"] != task_id]
    if len(remaining) == len(tasks):
        print("Task not found.")
        return remaining
    save_tasks(remaining)
    print("Task deleted.")
    return remaining
def ask_id():
    try:
        return int(input("Task id: "))
    except ValueError:
        print("Please enter a number.")
        return None

def edit_task(tasks, task_id, new_title):
    for t in tasks:
        if t["id"] == task_id:
            t["title"] = new_title
            save_tasks(tasks)
            print("Task updated.")
            return
    print("Task not found.")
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

def main():
    tasks = load_tasks()
    while True:
        print("\n1. Add  2. List  3. Complete  4. Delete  5. Edit  6. Quit")
        choice = input("Choose: ").strip()
        if choice == "1":
            title = input("Title: ").strip()
            if title:
                add_task(tasks, title, ask_due_date())
            else:
                print("Title cannot be empty.")
        elif choice == "2":
            list_tasks(tasks)
        elif choice == "3":
            task_id = ask_id()
            if task_id is not None:
                complete_task(tasks, task_id)
        elif choice == "4":
            task_id = ask_id()
            if task_id is not None:
                tasks = delete_task(tasks, task_id)
        elif choice == "5":
            task_id = ask_id()
            if task_id is not None:
                new_title = input("New title: ").strip()
                if new_title:
                    edit_task(tasks, task_id, new_title)
                else:
                    print("Title cannot be empty.")
        elif choice == "6":
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()