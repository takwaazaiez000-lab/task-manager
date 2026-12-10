from task_manager import get_connection

def add(client, title, **extra):
    return client.post("/add", data={"title": title, **extra}, follow_redirects=True)

def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"My Tasks" in response.data

def test_add_task_through_form(client):
    response = add(client, "Write tests", priority="high")
    assert b"Write tests" in response.data
    assert b"badge high" in response.data

def test_empty_title_is_ignored(client):
    add(client, "   ")
    assert b"No tasks to show" in client.get("/").data

def test_invalid_priority_becomes_medium(client):
    add(client, "Odd one", priority="<script>")
    with get_connection() as conn:
        row = conn.execute("SELECT priority FROM tasks").fetchone()
    assert row["priority"] == "medium"

def test_complete_task(client):
    add(client, "Finish me")
    client.post("/complete/1")
    with get_connection() as conn:
        assert conn.execute("SELECT done FROM tasks").fetchone()["done"] == 1

def test_delete_task(client):
    add(client, "Delete me")
    client.post("/delete/1")
    assert b"Delete me" not in client.get("/").data

def test_edit_task(client):
    add(client, "Before")
    client.post("/edit/1", data={"title": "After", "due": "", "priority": "low"})
    html = client.get("/").data
    assert b"After" in html
    assert b"Before" not in html

def test_edit_missing_task_redirects(client):
    assert client.get("/edit/999").status_code == 302

def test_search_finds_matching_tasks(client):
    add(client, "Study Python")
    add(client, "Buy groceries")
    html = client.get("/", query_string={"q": "python"}).data
    assert b"Study Python" in html
    assert b"Buy groceries" not in html

def test_search_percent_sign_is_not_a_wildcard(client):
    add(client, "Study")
    html = client.get("/", query_string={"q": "%"}).data
    assert b"No tasks match" in html

def test_filter_pending_hides_done_tasks(client):
    add(client, "Done task")
    add(client, "Open task")
    client.post("/complete/1")
    html = client.get("/", query_string={"show": "pending"}).data
    assert b"Open task" in html
    assert b"Done task" not in html

def test_sort_by_priority(client):
    add(client, "Low task", priority="low")
    add(client, "High task", priority="high")
    add(client, "Medium task", priority="medium")
    html = client.get("/", query_string={"sort": "priority"}).data.decode()
    assert html.index("High task") < html.index("Medium task") < html.index("Low task")