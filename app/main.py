"""
Module 05 Application: Documented Python REST API with FastAPI & SQLite Storage
Run locally with: uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import init_db
from app.routers.tasks import router as tasks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="TaskFlow Python REST API",
    description=(
        "A structured, authenticated Python REST API built with **FastAPI** and **SQLite** "
        "featuring Pydantic schema validation, parameterized SQL CRUD operations, "
        "automated endpoint tests, and interactive OpenAPI documentation."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(tasks_router)


@app.get("/", tags=["System"], summary="API Root Information")
def root() -> dict[str, str]:
    return {
        "service": "TaskFlow Python REST API",
        "version": "1.0.0",
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "health_url": "/health",
    }


@app.get("/health", tags=["System"], summary="Service Health Check")
def health_check() -> dict[str, str]:
    return {"status": "healthy", "database": "sqlite"}
