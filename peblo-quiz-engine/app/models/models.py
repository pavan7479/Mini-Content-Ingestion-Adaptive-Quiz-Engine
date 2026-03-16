from sqlalchemy import Column, Integer, String, Text, Float, Boolean, ForeignKey, DateTime, JSON

from sqlalchemy.sql import func
from app.database import Base

class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    subject = Column(String)
    topic = Column(String)
    grade = Column(Integer)
    created_at = Column(DateTime, default=func.now())

class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(Integer, primary_key=True)
    source_id = Column(Integer,ForeignKey("sources.id"))
    chunk_index = Column(Integer)
    text = Column(String)

class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True)
    chunk_id = Column(Integer,ForeignKey("chunks.id"))
    question = Column(String)
    type = Column(String)
    options = Column(JSON)
    answer = Column(String)
    difficulty = Column(String)

class StudentAnswer(Base):
    __tablename__ = "student_answers"

    id = Column(Integer, primary_key=True)
    student_id = Column(String)
    question_id = Column(Integer,ForeignKey("questions.id"))
    selected_answer = Column(String)
    is_correct = Column(Boolean)



class StudentProgress(Base):
    __tablename__ = "student_progress"

    id = Column(Integer, primary_key=True)

    student_id = Column(String, index=True)

    source_id = Column(Integer, ForeignKey("sources.id"))

    current_difficulty = Column(String, default="easy")

    total_questions = Column(Integer, default=0)
    total_correct = Column(Integer, default=0)

    score = Column(Float, default=0.0)

    difficulty_stats = Column(JSON)

