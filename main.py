from contextlib import asynccontextmanager

import requests

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from . import ai, models, schemas
from .database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Local AI-Powered CRUD API",
    description="FastAPI CRUD application with SQLite, SQLAlchemy and Ollama",
    lifespan=lifespan
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/notes", status_code=201, response_model=schemas.NoteOut)
def create_note(data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = models.Note(title=data.title, content=data.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.get("/notes", response_model=list[schemas.NoteOut])
def get_notes(db: Session = Depends(get_db)):
    return db.query(models.Note).all()


@app.get("/notes/{note_id}", response_model=schemas.NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)

    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")

    return note


@app.put("/notes/{note_id}", response_model=schemas.NoteOut)
def update_note(
    note_id: int,
    data: schemas.NoteIn,
    db: Session = Depends(get_db)
):
    note = db.get(models.Note, note_id)

    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")

    note.title = data.title
    note.content = data.content

    db.commit()
    db.refresh(note)
    return note


@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)

    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")

    db.delete(note)
    db.commit()

    return {"message": "Note deleted successfully"}


@app.post("/ai/ask", response_model=schemas.QAOut)
def ask_ai(data: schemas.Question, db: Session = Depends(get_db)):
    try:
        answer = ai.ask_model(data.question)

    except (
        requests.exceptions.RequestException,
        KeyError,
        ValueError
    ):
        raise HTTPException(
            status_code=503,
            detail="Local AI service is unavailable"
        )

    history = models.QAHistory(
        question=data.question,
        answer=answer
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return history


@app.get("/ai/history", response_model=list[schemas.QAOut])
def get_ai_history(db: Session = Depends(get_db)):
    return (
        db.query(models.QAHistory)
        .order_by(models.QAHistory.id.desc())
        .all()
    )
