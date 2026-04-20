from __future__ import annotations

from pydantic import BaseModel


class QuestionCreate(BaseModel):
    text: str
    reference: str | None = None


class QuestionUpdate(BaseModel):
    text: str | None = None
    reference: str | None = None
