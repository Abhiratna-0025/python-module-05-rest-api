"""
Pydantic v2 Request & Response Schemas with Validation Rules and OpenAPI Examples
"""

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

PriorityLevel = Literal["low", "medium", "high"]
TaskStatus = Literal["pending", "in_progress", "completed"]


class TaskCreate(BaseModel):
    title: str = Field(
        ...,
        min_length=3,
        max_length=120,
        description="Short, descriptive task title",
        examples=["Implement FastAPI SQLite CRUD Endpoints"],
    )
    description: str = Field(
        default="",
        max_length=500,
        description="Detailed task notes or acceptance criteria",
        examples=["Add GET, POST, PUT, and DELETE endpoints backed by parameterized SQL queries."],
    )
    priority: PriorityLevel = Field(
        default="medium",
        description="Task urgency level: low, medium, or high",
        examples=["high"],
    )
    status: TaskStatus = Field(
        default="pending",
        description="Workflow state: pending, in_progress, or completed",
        examples=["pending"],
    )


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    priority: PriorityLevel | None = Field(default=None)
    status: TaskStatus | None = Field(default=None)


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    title: str = Field(..., examples=["Implement FastAPI SQLite CRUD Endpoints"])
    description: str = Field(..., examples=["Add GET, POST, PUT, and DELETE endpoints."])
    priority: PriorityLevel = Field(..., examples=["high"])
    status: TaskStatus = Field(..., examples=["pending"])
    created_at: str = Field(..., examples=["2026-12-18 10:30:00"])
    updated_at: str = Field(..., examples=["2026-12-18 10:30:00"])


class TaskListResponse(BaseModel):
    total: int
    items: list[TaskResponse]


class MessageResponse(BaseModel):
    detail: str
