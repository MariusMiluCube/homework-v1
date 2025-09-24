from pydantic import BaseModel
from typing import List, Optional


class QuizItem(BaseModel):
    id: str
    question: str
    options: List[str]
    correct_option: int
    explanation: Optional[str] = None


class AnswerRequest(BaseModel):
    id: str
    user_answer: int


class AnswerResult(BaseModel):
    correct: bool
    correct_option: int
    message: str
