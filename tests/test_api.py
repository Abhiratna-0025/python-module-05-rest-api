"""
Automated API Endpoint Tests using FastAPI TestClient & Pytest
Run with: pytest -v
"""

from collections.abc import Generator
from pathlib import Path
import sqlite3
import pytest
from fastapi.testclient import TestClient
from app.database import get_db, get_db_connection, init_db
from app.main import app

VALID_HEADERS = {"X-API-Key": "codomax-dev-key-2026"}


@pytest.fixture()
def client(tmp_path: Path) -> Generator[TestClient, None, None]:
    test_db = tmp_path / "test_tasks.db"
    init_db(test_db)

    def override_get_db() -> Generator[sqlite3.Connection, None, None]:
        conn = get_db_connection(test_db)
        try:
            yield conn
        finally:
            conn.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_health_and_root_public_endpoints(client: TestClient) -> None:
    root_res = client.get("/")
    assert root_res.status_code == 200
    assert root_res.json()["docs_url"] == "/docs"

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json() == {"status": "healthy", "database": "sqlite"}


def test_authentication_rejects_missing_or_wrong_api_key(client: TestClient) -> None:
    no_key = client.get("/api/v1/tasks")
    assert no_key.status_code == 401

    wrong_key = client.get("/api/v1/tasks", headers={"X-API-Key": "wrong-key"})
    assert wrong_key.status_code == 401


def test_schema_validation_rejects_invalid_payload(client: TestClient) -> None:
    bad_payload = {
        "title": "Hi",  # Too short (min_length=3)
        "priority": "urgent",  # Invalid Literal
    }
    res = client.post("/api/v1/tasks", json=bad_payload, headers=VALID_HEADERS)
    assert res.status_code == 422


def test_full_task_crud_lifecycle(client: TestClient) -> None:
    # 1. CREATE (POST)
    create_res = client.post(
        "/api/v1/tasks",
        json={
            "title": "Build FastAPI SQLite CRUD API",
            "description": "Implement endpoints, auth, and tests",
            "priority": "high",
            "status": "pending",
        },
        headers=VALID_HEADERS,
    )
    assert create_res.status_code == 201
    created = create_res.json()
    task_id = created["id"]
    assert created["title"] == "Build FastAPI SQLite CRUD API"
    assert created["priority"] == "high"

    # 2. READ ALL + FILTER (GET)
    list_res = client.get("/api/v1/tasks?priority=high", headers=VALID_HEADERS)
    assert list_res.status_code == 200
    body = list_res.json()
    assert body["total"] == 1
    assert body["items"][0]["id"] == task_id

    # 3. READ SINGLE (GET /{id})
    get_res = client.get(f"/api/v1/tasks/{task_id}", headers=VALID_HEADERS)
    assert get_res.status_code == 200
    assert get_res.json()["status"] == "pending"

    # 4. UPDATE (PUT /{id})
    update_res = client.put(
        f"/api/v1/tasks/{task_id}",
        json={"status": "completed", "priority": "medium"},
        headers=VALID_HEADERS,
    )
    assert update_res.status_code == 200
    assert update_res.json()["status"] == "completed"
    assert update_res.json()["priority"] == "medium"

    # 5. DELETE (DELETE /{id})
    del_res = client.delete(f"/api/v1/tasks/{task_id}", headers=VALID_HEADERS)
    assert del_res.status_code == 200

    # 6. VERIFY 404 AFTER DELETE
    missing_res = client.get(f"/api/v1/tasks/{task_id}", headers=VALID_HEADERS)
    assert missing_res.status_code == 404
