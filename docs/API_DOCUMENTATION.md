# TaskFlow REST API — Endpoint & Architecture Documentation

## 1. Architecture Overview
- **Framework:** FastAPI (`app/main.py`, `app/routers/tasks.py`)
- **Database:** SQLite (`tasks_api.db`) accessed through parameterized SQL statements (`app/database.py`)
- **Validation:** Pydantic v2 models (`app/schemas.py`) enforcing field types, string lengths, and allowed enum literals
- **Authentication:** API Key header verification (`X-API-Key: codomax-dev-key-2026`) using constant-time comparison (`app/auth.py`)
- **Interactive Docs:** Auto-generated OpenAPI/Swagger UI at `http://127.0.0.1:8000/docs` and ReDoc at `http://127.0.0.1:8000/redoc`

---

## 2. Database Schema (SQLite)

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    priority TEXT NOT NULL DEFAULT 'medium',
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
```

---

## 3. REST API Endpoints Reference

| Method | Endpoint | Auth Required | Description | Success Status |
| :--- | :--- | :---: | :--- | :---: |
| `GET` | `/` | No | Service metadata and documentation links | `200 OK` |
| `GET` | `/health` | No | Service and SQLite database health check | `200 OK` |
| `POST` | `/api/v1/tasks` | Yes (`X-API-Key`) | Create a new task record | `201 Created` |
| `GET` | `/api/v1/tasks` | Yes (`X-API-Key`) | List tasks with optional `status`, `priority`, `limit`, `offset` | `200 OK` |
| `GET` | `/api/v1/tasks/{task_id}` | Yes (`X-API-Key`) | Fetch a single task by integer ID | `200 OK` |
| `PUT` | `/api/v1/tasks/{task_id}` | Yes (`X-API-Key`) | Update task title, description, priority, or status | `200 OK` |
| `DELETE` | `/api/v1/tasks/{task_id}` | Yes (`X-API-Key`) | Permanently delete a task record | `200 OK` |

---

## 4. Sample `curl` Requests

```bash
# 1. Create a task
curl -X POST "http://127.0.0.1:8000/api/v1/tasks" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: codomax-dev-key-2026" \
  -d '{"title": "Complete Module 05", "description": "Push FastAPI project to GitHub", "priority": "high", "status": "in_progress"}'

# 2. List all high-priority tasks
curl -X GET "http://127.0.0.1:8000/api/v1/tasks?priority=high" \
  -H "X-API-Key: codomax-dev-key-2026"

# 3. Update task status to completed
curl -X PUT "http://127.0.0.1:8000/api/v1/tasks/1" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: codomax-dev-key-2026" \
  -d '{"status": "completed"}'

# 4. Delete a task
curl -X DELETE "http://127.0.0.1:8000/api/v1/tasks/1" \
  -H "X-API-Key: codomax-dev-key-2026"
```
