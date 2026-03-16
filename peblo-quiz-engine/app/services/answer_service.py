from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from app.models.models import Question, StudentAnswer, StudentProgress, Chunk


def submit_answer(db: Session, student_id: str, question_id: int, answer: str):

    # fetch question
    question = db.query(Question).filter(Question.id == question_id).first()

    if not question:
        raise ValueError("Question not found")

    # normalize answers
    user_answer = str(answer).strip().lower()
    correct_answer = str(question.answer).strip().lower()

    is_correct = user_answer == correct_answer

    # save student answer
    student_answer = StudentAnswer(
        student_id=student_id,
        question_id=question_id,
        selected_answer=answer,
        is_correct=is_correct
    )

    db.add(student_answer)

    # -----------------------------------
    # fetch chunk using chunk_id
    # -----------------------------------

    chunk = db.query(Chunk).filter(Chunk.id == question.chunk_id).first()

    if not chunk:
        raise ValueError("Chunk not found")

    source_id = chunk.source_id

    # -----------------------------------
    # fetch student progress correctly
    # -----------------------------------

    progress = (
        db.query(StudentProgress)
        .filter(
            StudentProgress.student_id == student_id,
            StudentProgress.source_id == source_id
        )
        .first()
    )

    if not progress:
        raise ValueError("Student progress not found")

    # -----------------------------------
    # update totals
    # -----------------------------------

    progress.total_questions += 1

    if is_correct:
        progress.total_correct += 1

    # update score
    if progress.total_questions:
        progress.score = round(
            (progress.total_correct / progress.total_questions) * 100, 2
        )
    else:
        progress.score = 0.0

    # -----------------------------------
    # difficulty stats
    # -----------------------------------

    stats = progress.difficulty_stats

    if not stats:
        stats = {
            "easy": {"correct": 0, "wrong": 0},
            "medium": {"correct": 0, "wrong": 0},
            "hard": {"correct": 0, "wrong": 0}
        }

    difficulty = question.difficulty

    if is_correct:
        stats[difficulty]["correct"] += 1
    else:
        stats[difficulty]["wrong"] += 1

    progress.difficulty_stats = stats
    flag_modified(progress, "difficulty_stats")

    # -----------------------------------
    # adaptive difficulty logic
    # -----------------------------------

    current = progress.current_difficulty

    if is_correct:

        if current == "easy":
            progress.current_difficulty = "medium"

        elif current == "medium":
            progress.current_difficulty = "hard"

    else:

        if current == "hard":
            progress.current_difficulty = "medium"

        elif current == "medium":
            progress.current_difficulty = "easy"

    # -----------------------------------
    # commit changes
    # -----------------------------------

    db.commit()

    return {
        "correct": is_correct,
        "correct_answer": question.answer,
        "new_difficulty": progress.current_difficulty,
        "score": progress.score
    }

