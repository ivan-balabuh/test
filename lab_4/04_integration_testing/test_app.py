import json
import sqlite3
import pytest

from app import create_app, export_tasks, init_db


@pytest.fixture
def temp_env(tmp_path):
    db_file = tmp_path / "test_tasks.db"
    json_file = tmp_path / "tasks_export.json"
    app = create_app(db_path=db_file, export_path=json_file)
    client = app.test_client()
    return {
        "tmp_path": tmp_path,
        "db_file": db_file,
        "json_file": json_file,
        "app": app,
        "client": client,
    }


def test_export_empty_list(tmp_path):
    db_file = tmp_path / "empty.db"
    json_file = tmp_path / "empty.json"
    init_db(db_file)

    exported = export_tasks(db_file, json_file)

    assert exported == []
    assert json_file.exists()
    assert json.loads(json_file.read_text(encoding="utf-8")) == []


def test_corrupted_json_file_is_overwritten_cleanly(tmp_path):
    db_file = tmp_path / "corrupt.db"
    json_file = tmp_path / "corrupt.json"
    init_db(db_file)

    # Імітуємо пошкоджений JSON-файл
    json_file.write_text("{broken json :::", encoding="utf-8")

    with sqlite3.connect(db_file) as conn:
        conn.execute("INSERT INTO tasks (title) VALUES (?)", ("Перевірити JSON",))
        conn.commit()

    export_tasks(db_file, json_file)
    content = json.loads(json_file.read_text(encoding="utf-8"))
    assert len(content) == 1
    assert content[0]["title"] == "Перевірити JSON"


def test_two_tasks_order_in_db(temp_env):
    client = temp_env["client"]
    db_file = temp_env["db_file"]

    r1 = client.post("/tasks", json={"title": "Перше завдання"})
    r2 = client.post("/tasks", json={"title": "Друге завдання"})

    assert r1.status_code == 201
    assert r2.status_code == 201

    with sqlite3.connect(db_file) as conn:
        rows = conn.execute("SELECT title FROM tasks ORDER BY id ASC").fetchall()

    assert [row[0] for row in rows] == ["Перше завдання", "Друге завдання"]


def test_create_task_and_missing_title_400(temp_env):
    client = temp_env["client"]

    # Валідний запит (201)
    created = client.post("/tasks", json={"title": "Вивчити pytest"})
    assert created.status_code == 201
    body = created.get_json()
    assert body["title"] == "Вивчити pytest"
    assert "id" in body

    # Список завдань (200)
    listed = client.get("/tasks")
    assert listed.status_code == 200
    assert len(listed.get_json()["tasks"]) == 1

    # Запит без поля title (400)
    bad_request = client.post("/tasks", json={})
    assert bad_request.status_code == 400


def test_delete_task_updates_db_and_json(temp_env):
    client = temp_env["client"]
    db_file = temp_env["db_file"]
    json_file = temp_env["json_file"]

    t1 = client.post("/tasks", json={"title": "Завдання 1"}).get_json()
    t2 = client.post("/tasks", json={"title": "Завдання 2"}).get_json()

    # Перевіряємо, що обидва потрапили в JSON-експорт
    exported_before = json.loads(json_file.read_text(encoding="utf-8"))
    assert [item["title"] for item in exported_before] == ["Завдання 1", "Завдання 2"]

    # Видаляємо перше завдання
    del_resp = client.delete(f"/tasks/{t1['id']}")
    assert del_resp.status_code == 200

    # Перевіряємо SQLite
    with sqlite3.connect(db_file) as conn:
        db_rows = conn.execute("SELECT id, title FROM tasks ORDER BY id ASC").fetchall()
    assert db_rows == [(t2["id"], "Завдання 2")]

    # Перевіряємо JSON-файл після видалення
    exported_after = json.loads(json_file.read_text(encoding="utf-8"))
    assert exported_after == [{"id": t2["id"], "title": "Завдання 2"}]