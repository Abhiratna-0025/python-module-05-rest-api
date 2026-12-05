"""
Structured REST Endpoints for Task CRUD Operations Using SQLite & SQL
"""

import sqlite3
from fastapi import APIRouter, Depends, HTTPException, Query, status
from app.auth import verify_api_key
from app.database import get_db
from app.schemas import (
    MessageResponse,
    PriorityLevel,
    TaskCreate,
    TaskListResponse,
    TaskResponse,
    TaskStatus,
    TaskUpdate,
)

router = APIRouter(
    prefix="/api/v1/tasks",
    tags=["Tasks"],
    dependencies=[Depends(verify_api_key)],
)


def _fetch_task_or_404(conn: sqlite3.Connection, task_id: int) -> dict:
    row = conn.execute(
        "SELECT id, title, description, priority, status, created_at, updated_at FROM tasks WHERE id = ?;",
        (task_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id={task_id} was not found.",
        )
    return dict(row)


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    responses={401: {"model": MessageResponse, "description": "Missing or invalid X-API-Key"}},
)
def create_task(payload: TaskCreate, conn: sqlite3.Connection = Depends(get_db)) -> TaskResponse:
    cursor = conn.execute(
        """
        INSERT INTO tasks (title, description, priority, status)
        VALUES (?, ?, ?, ?);
        """,
        (payload.title.strip(), payload.description.strip(), payload.priority, payload.status),
    )
    conn.commit()
    created_row = _fetch_task_or_404(conn, int(cursor.lastrowid))
    return TaskResponse(**created_row)


@router.get(
    "",
    response_model=TaskListResponse,
    summary="List tasks with optional filtering and pagination",
    responses={401: {"model": MessageResponse}},
)
def list_tasks(
    status_filter: TaskStatus | None = Query(default=None, alias="status", description="Filter by task status"),
    priority: PriorityLevel | None = Query(default=None, description="Filter by priority level"),
    limit: int = Query(default=20, ge=1, le=100, description="Max items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
    conn: sqlite3.Connection = Depends(get_db),
) -> TaskListResponse:
    conditions: list[str] = []
    params: list[object] = []

    if status_filter is not None:
        conditions.append("status = ?")
        params.append(status_filter)
    if priority is not None:
        conditions.append("priority = ?")
        params.append(priority)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    total_row = conn.execute(f"SELECT COUNT(*) AS cnt FROM tasks {where_clause};", params).fetchone()
    total_count = int(total_row["cnt"]) if total_row else 0

    rows = conn.execute(
        f"""
        SELECT id, title, description, priority, status, created_at, updated_at
        FROM tasks
        {where_clause}
        ORDER BY id DESC
        LIMIT ? OFFSET ?;
        """,
        [*params, limit, offset],
    ).fetchall()

    items = [TaskResponse(**dict(r)) for r in rows]
    return TaskListResponse(total=total_count, items=items)


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Retrieve a single task by ID",
    responses={401: {"model": MessageResponse}, 404: {"model": MessageResponse}},
)
def get_task(task_id: int, conn: sqlite3.Connection = Depends(get_db)) -> TaskResponse:
    task = _fetch_task_or_404(conn, task_id)
    return TaskResponse(**task)


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update an existing task",
    responses={401: {"model": MessageResponse}, 404: {"model": MessageResponse}},
)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    conn: sqlite3.Connection = Depends(get_db),
) -> TaskResponse:
    existing = _fetch_task_or_404(conn, task_id)

    new_title = payload.title.strip() if payload.title is not None else existing["title"]
    new_desc = payload.description.strip() if payload.description is not None else existing["description"]
    new_priority = payload.priority if payload.priority is not None else existing["priority"]
    new_status = payload.status if payload.status is not None else existing["status"]

    conn.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, priority = ?, status = ?, updated_at = datetime('now')
        WHERE id = ?;
        """,
        (new_title, new_desc, new_priority, new_status, task_id),
    )
    conn.commit()
    updated = _fetch_task_or_404(conn, task_id)
    return TaskResponse(**updated)


@router.delete(
    "/{task_id}",
    response_model=MessageResponse,
    summary="Delete a task by ID",
    responses={401: {"model": MessageResponse}, 404: {"model": MessageResponse}},
)
def delete_task(task_id: int, conn: sqlite3.Connection = Depends(get_db)) -> MessageResponse:
    _fetch_task_or_404(conn, task_id)
    conn.execute("DELETE FROM tasks WHERE id = ?;", (task_id,))
    conn.commit()
    return MessageResponse(detail=f"Task with id={task_id} deleted successfully.")
