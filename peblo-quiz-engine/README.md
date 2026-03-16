# Peblo Technical Documentation

## 🏗 Project Structure

Peblo follows a modular FastAPI architecture, separating concerns across API routes, business logic (services), and data management.

```text
peblo-quiz-engine/
├── app/
│   ├── api/                # API Endpoints (FastAPI Routers)
│   ├── llm/                # Gemini Integration & Prompt Templates
│   ├── models/             # SQLAlchemy Database Models
│   ├── schemas/            # Pydantic Models for Validation
│   ├── services/           # Core Business Logic (Ingestion, Generation, Adaptive Logic)
│   ├── static/             # Frontend Assets (HTML, CSS, JS)
│   ├── database.py         # SQLAlchemy Setup
│   └── main.py             # Entry Point
├── data/                   # PDF Storage
├── peblo.db                # SQLite Database
└── README.md               # Quick Start
```

## 📐 Architecture & Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: SQLite (SQLAlchemy ORM)
- **AI Engine**: Google Gemini Pro
- **Frontend**: Vanilla JS, Tailwind CSS (CDN)
- **PDF Processing**: PyMuPDF / semantic chunking logic

## 🔄 Flow of Execution

1.  **Ingestion Phase**:
    - User uploads a PDF with a specific naming convention (metadata).
    - `ingestion_service` parses the PDF, extracts text, and uses `chunk_service` to create semantic blocks.
    - Metadata and chunks are stored in the database.
2.  **Generation Phase**:
    - User triggers generation for a `source_id`.
    - `question_generation_service` fetches chunks, batches them, and prompts Gemini to generate MCQ/TF/FIB questions.
    - Questions are parsed from JSON and stored with difficulty tags.
3.  **Quiz Phase**:
    - Student starts a quiz. `quiz_service` initializes `StudentProgress`.
    - Questions are fetched based on the student's `current_difficulty`.
4.  **Adaptive Feedback Loop**:
    - Student submits an answer.
    - `answer_service` validates the response, updates stats, and **adjusts difficulty** dynamically (Correct -> Level Up; Incorrect -> Level Down).

## 🗄 Database Structure

- **Sources**: Metadata about the document (Grade, Subject, Topic).
- **Chunks**: Text segments linked to a Source.
- **Questions**: Generated questions linked to a Chunk, with difficulty levels.
- **StudentProgress**: Tracks student mastery for a specific Source, current difficulty, and performance stats.
- **StudentAnswers**: Log of all student responses for analytics.

## 🧠 Core Logics

### Adaptive Difficulty Adjustment
The system uses a state-based difficulty model:
- **Starts at "Easy"**.
- **Correct Answer**: Promotes difficulty (`Easy` -> `Medium` -> `Hard`).
- **Incorrect Answer**: Demotes difficulty (`Hard` -> `Medium` -> `Easy`).

### Question Fallback Mechanism
If no questions exist for the target difficulty, the system searches in a fallback order:
- **Hard**: `[Hard, Medium, Easy]`
- **Medium**: `[Medium, Hard, Easy]`
- **Easy**: `[Easy, Medium, Hard]`

## 🚀 Recent Improvements & Bug Fixes

- **Database Management**: Ensured all routes correctly close database sessions via `Depends(get_db)` or explicit `finally` blocks.
- **Progress Tracking**: Fixed a bug where `StudentProgress` was not correctly filtered by both `student_id` and `source_id`.
- **API Rate Handling**: Implemented batching (3 chunks per request) and retry logic (HTTP 429) in the question generation pipeline.
- **Response Validation**: Robust regex-based JSON extraction from LLM responses.

## 🚧 Challenges & Solutions

- **LLM Output Consistency**: Prompted LLM for strict JSON formats and added manual parsing logic to handle markdown blocks.
- **Rate Limiting**: Introduced 5-second delays and exponential-like retries for Gemini API limits.
- **State Management**: Used SQLAlchemy's `flag_modified` to ensure JSON-type `difficulty_stats` are correctly persisted.

## 🔮 Future Scope

- **RAG Implementation**: Use vector embeddings (FAISS/Chroma) for more precise question context retrieval.
- **Authentication**: Add JWT-based user auth for teachers and students.
- **Advanced Analytics**: Visual dashboards for student progress and topic-wise mastery.
- **Support for More File Types**: DOCX, Images (via OCR), and YouTube transcripts.
