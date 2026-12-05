# Module 05: Python Application Development — TaskFlow REST API

## Overview
This repository contains FastAPI routing exercises, SQLite SQL CRUD scripts, automated endpoint tests, API documentation, and a full **TaskFlow Python REST API** built for **Module 05 (Python Application Development)**.

## Project Structure

```text
python-module-05-rest-api/
├── app/
│   ├── __init__.py
│   ├── auth.py              # X-API-Key header authentication dependency
│   ├── database.py          # SQLite connection & SQL schema initialization
│   ├── main.py              # FastAPI application entry point & OpenAPI config
│   ├── schemas.py           # Pydantic v2 validation models & OpenAPI examples
│   └── routers/
│       ├── __init__.py
│       └── tasks.py         # Structured /api/v1/tasks SQL CRUD endpoints
├── docs/
│   └── API_DOCUMENTATION.md # Endpoint table, SQL schema & curl examples
├── practice/
│   ├── 01_fastapi_routing_fundamentals.py
│   └── 02_sqlite_sql_crud.py
├── tests/
│   ├── __init__.py
│   └── test_api.py          # Pytest + TestClient automated endpoint suite
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup, Run & Testing (PowerShell)

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run SQLite SQL CRUD practice script
python practice/02_sqlite_sql_crud.py

# 4. Run automated endpoint tests
pytest -v

# 5. Start the FastAPI server
uvicorn app.main:app --reload
```

Once running, open **http://127.0.0.1:8000/docs** for interactive Swagger UI documentation (click **Authorize** and enter `codomax-dev-key-2026`).
