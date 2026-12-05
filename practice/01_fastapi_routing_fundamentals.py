"""
Module 05 - Practice 01: FastAPI Fundamentals, Routing, Endpoints & HTTP Methods
Run locally with: uvicorn practice.01_fastapi_routing_fundamentals:app --reload
"""

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI(
    title="FastAPI Routing Fundamentals Demo",
    description="Demonstrates GET, POST, PUT, DELETE endpoints with path, query, and body parameters.",
    version="1.0.0",
)


class NoteIn(BaseModel):
    title: str = Field(..., min_length=2, max_length=100, examples=["FastAPI Routing"])
    tag: str = Field(default="general", examples=["backend"])


class NoteOut(NoteIn):
    id: int


# In-memory store for routing demonstration
notes_db: dict[int, NoteOut] = {
    1: NoteOut(id=1, title="Understand HTTP Methods", tag="http"),
    2: NoteOut(id=2, title="Explore Path & Query Params", tag="fastapi"),
}
next_id = 3


@app.get("/", tags=["Root"])
def read_root() -> dict[str, str]:
    return {"message": "Welcome to FastAPI Routing Fundamentals! Visit /docs for Swagger UI."}


@app.get("/notes", response_model=list[NoteOut], tags=["Notes"])
def list_notes(tag: str | None = Query(default=None, description="Optional filter by tag")) -> list[NoteOut]:
    items = list(notes_db.values())
    if tag:
        items = [item for item in items if item.tag.lower() == tag.lower()]
    return items


@app.get("/notes/{note_id}", response_model=NoteOut, tags=["Notes"])
def get_note(note_id: int) -> NoteOut:
    if note_id not in notes_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Note {note_id} not found")
    return notes_db[note_id]


@app.post("/notes", response_model=NoteOut, status_code=status.HTTP_201_CREATED, tags=["Notes"])
def create_note(payload: NoteIn) -> NoteOut:
    global next_id
    note = NoteOut(id=next_id, title=payload.title, tag=payload.tag)
    notes_db[next_id] = note
    next_id += 1
    return note


@app.put("/notes/{note_id}", response_model=NoteOut, tags=["Notes"])
def update_note(note_id: int, payload: NoteIn) -> NoteOut:
    if note_id not in notes_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Note {note_id} not found")
    updated = NoteOut(id=note_id, title=payload.title, tag=payload.tag)
    notes_db[note_id] = updated
    return updated


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Notes"])
def delete_note(note_id: int) -> None:
    if note_id not in notes_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Note {note_id} not found")
    del notes_db[note_id]
