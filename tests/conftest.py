import pytest
import task_manager

@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Give every test its own empty database, so tests never touch tasks.db."""
    monkeypatch.setattr(task_manager, "DB", str(tmp_path / "test.db"))
    task_manager.init_db()

@pytest.fixture
def client():
    from app import app
    app.config["TESTING"] = True
    return app.test_client()