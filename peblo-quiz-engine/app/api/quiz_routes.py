from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.question_generation_service import generate_questions_for_source
from app.services.quiz_service import get_quiz_questions
from app.services.answer_service import submit_answer
from app.schemas.pydantic_models import (
    GenerateQuizRequest,
    GenerateQuizResponse,
    QuizRequest,
    QuizResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse
)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/generate-quiz", response_model=GenerateQuizResponse)
def generate_quiz(request: GenerateQuizRequest, db: Session = Depends(get_db)):

    total = generate_questions_for_source(db, request.source_id)

    return {
        "message": "Quiz questions generated successfully",
        "questions_created": total
    }


@router.post("/quiz", response_model=QuizResponse)
def quiz(request: QuizRequest, db: Session = Depends(get_db)):

    questions = get_quiz_questions(db, request.student_id, request.source_id)

    return {
        "count": len(questions),
        "questions": questions
    }


@router.post("/submit-answer", response_model=SubmitAnswerResponse)
def answer_submission(request: SubmitAnswerRequest, db: Session = Depends(get_db)):

    result = submit_answer(db, request.student_id, request.question_id, request.selected_answer)

    return result