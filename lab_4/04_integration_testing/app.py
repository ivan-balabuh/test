import json
import sqlite3
from pathlib import Path
from flask import Flask, jsonify, request


def init_db(db_path: str | Path) -> None:
    """Створює таблицю tasks у SQLite, якщо вона ще не існує."""
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL
            )
            """
        )
        conn.commit()


def get_tasks(db_path: str | Path) -> list[dict]:
    """Повертає список завдань у порядку створення."""
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT id, title FROM tasks ORDER BY id ASC").fetchall()
        return [{"id": row["id"], "title": row["title"]} for row in rows]


def export_tasks(db_path: str | Path, output_path: str | Path) -> list[dict]:
    """Експортує завдання з SQLite у JSON-файл і повертає список завдань."""
    tasks = get_tasks(db_path)
    target = Path(output_path)
    target.write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return tasks


def create_app(db_path: str | Path = "tasks.db", export_path: str | Path | None = None) -> Flask:
    app = Flask(__name__)
    app.config["DB_PATH"] = str(db_path)
    app.config["EXPORT_PATH"] = str(export_path) if export_path else None

    init_db(app.config["DB_PATH"])

    def _maybe_export() -> None:
        if app.config["EXPORT_PATH"]:
            export_tasks(app.config["DB_PATH"], app.config["EXPORT_PATH"])

    @app.get("/tasks")
    def list_tasks():
        tasks = get_tasks(app.config["DB_PATH"])
        return jsonify({"tasks": tasks}), 200

    @app.post("/tasks")
    def add_task():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not data.get("title") or not str(data["title"]).strip():
            return jsonify({"error": "Field 'title' is required"}), 400

        title = str(data["title"]).strip()
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            cursor = conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
            conn.commit()
            task_id = cursor.lastrowid

        _maybe_export()
        return jsonify({"id": task_id, "title": title}), 201

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id: int):
        with sqlite3.connect(app.config["DB_PATH"]) as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
            if cursor.rowcount == 0:
                return jsonify({"error": "Task not found"}), 404

        _maybe_export()
        return jsonify({"deleted_id": task_id}), 200

    return app