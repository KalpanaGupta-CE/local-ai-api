from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)


class NoteOut(NoteIn):
    id: int

    model_config = ConfigDict(from_attributes=True)


class Question(BaseModel):
    question: str = Field(min_length=1)


class QAOut(BaseModel):
    id: int
    question: str
    answer: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
