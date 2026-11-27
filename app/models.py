from pydantic import BaseModel, Field


class NoteIn(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    subject: str = Field(min_length=2, max_length=60)
    content: str = Field(min_length=80, max_length=8000)


class Flashcard(BaseModel):
    question: str
    answer: str


class StudyPack(BaseModel):
    summary: str
    key_points: list[str]
    flashcards: list[Flashcard]
    quiz_questions: list[str]
    confidence_note: str