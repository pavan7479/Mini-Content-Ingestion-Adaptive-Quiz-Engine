from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import func

from app.models.models import Question, StudentAnswer, StudentProgress, Chunk


def get_quiz_questions(db: Session, student_id: str, source_id: int):

    # get student progress
    progress = (
        db.query(StudentProgress)
        .filter(
            StudentProgress.student_id == student_id,
            StudentProgress.source_id == source_id
        )
        .first()
    )

    # first time student
    if not progress:

        progress = StudentProgress(
            student_id=student_id,
            source_id=source_id,
            current_difficulty="easy",
            difficulty_stats={
                "easy": {"correct": 0, "wrong": 0},
                "medium": {"correct": 0, "wrong": 0},
                "hard": {"correct": 0, "wrong": 0}
            }
        )

        db.add(progress)
        db.commit()
        db.refresh(progress)

    current_difficulty = progress.current_difficulty

    # answered questions
    answered_ids_query = (
        db.query(StudentAnswer.question_id)
        .filter(StudentAnswer.student_id == student_id)
        .subquery()
    )

    # Fallback logic based on current difficulty
    fallbacks = {
        "hard": ["hard", "medium", "easy"],
        "medium": ["medium", "hard", "easy"],
        "easy": ["easy", "medium", "hard"]
    }

    ordered_difficulties = fallbacks.get(current_difficulty, ["easy", "medium", "hard"])

    selected_question = None

    for diff in ordered_difficulties:

        result = (
            db.query(Question)
            .join(Chunk)
            .filter(
                Chunk.source_id == source_id,
                Question.difficulty == diff,
                ~Question.id.in_(answered_ids_query)
            )
            .order_by(func.random())
            .first()
        )

        if result:
            selected_question = result
            break

    if not selected_question:
        return []

    # format response
    return [{
        "question_id": selected_question.id,
        "question": selected_question.question,
        "type": selected_question.type,
        "options": selected_question.options,
        "difficulty": selected_question.difficulty
    }]