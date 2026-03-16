from pydantic import BaseModel
from typing import List, Optional

class SubmitAnswerRequest(BaseModel):
    student_id: str
    question_id: int
    selected_answer: str

class SubmitAnswerResponse(BaseModel):
    correct: bool
    correct_answer: str
    new_difficulty: str
    score: float

class GenerateQuizRequest(BaseModel):
    source_id: int

class GenerateQuizResponse(BaseModel):
    message: str
    questions_created: int

class IngestMetadata(BaseModel):
    subject: str
    topic: str
    grade: int

class IngestResponse(BaseModel):
    source_id: int
    documents: int
    chunks_stored: int
    grade: int
    subject: str
    topic: str

class QuizRequest(BaseModel):
    student_id: str
    source_id: int

class QuizQuestion(BaseModel):
    question_id: int
    question: str
    type: str
    options: Optional[List[str]] = None
    difficulty: str

class QuizResponse(BaseModel):
    count: int
    questions: List[QuizQuestion]
