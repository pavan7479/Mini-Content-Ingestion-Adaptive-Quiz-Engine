# Mini Content Ingestion + Adaptive Quiz Engine

Professional backend system for educational content processing and adaptive assessment.

## 1. Project Overview
This project is an AI-driven backend system designed to transform educational PDFs into interactive learning experiences. It automates the extraction and chunking of content, utilizes Large Language Models (LLM) for high-quality question generation, and provides a dynamic quiz platform that adjusts to a student's performance in real-time.

## 2. System Architecture
The system follows a modular micro-service inspired architecture within a FastAPI framework:
- **Ingestion Layer**: Handles PDF uploads and metadata extraction.
- **Processing Layer**: Performs semantic text extraction and chunking using PyMuPDF.
- **AI Intelligence Layer**: Integrates with Google Gemini API to generate structured quiz questions (MCQ, TF, FIB).
- **Data Persistence**: Uses SQLAlchemy ORM with a SQLite database for structured storage of sources, chunks, questions, and student progress.
- **Adaptive Engine**: Processes student answers and dynamically updates the mastery track.

## 3. Folder Structure
```text
peblo-quiz-engine/
├── app/
│   ├── api/                # REST API endpoints (FastAPI routers)
│   ├── llm/                # AI integration and prompt management
│   ├── models/             # SQLAlchemy database models
│   ├── schemas/            # Pydantic data validation models
│   ├── services/           # Core business and adaptive logic
│   ├── static/             # Frontend assets (UI layer)
│   ├── utils/              # Helper utilities (PDF parsing, metadata)
│   ├── database.py         # DB connection and session management
│   └── main.py             # Application entry point
├── data/
│   └── uploaded_pdfs/      # Temporary storage for ingested documents
├── .env                    # Environment secrets
├── peblo.db                # Persistent SQLite storage
└── requirements.txt        # Project dependencies
```

## 4. Setup Instructions
1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd peblo-quiz-engine
   ```
2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure Environment**:
   Copy the example environment file and add your Gemini API key.
   ```bash
   cp .env.example .env
   ```

## 5. Environment Variables (.env.example)
```env
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=sqlite:///./peblo.db
```

## 6. API Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/ingest` | Uploads and processes a new PDF document. |
| `POST` | `/api/generate-quiz` | Triggers AI question generation for a specific source. |
| `POST` | `/api/quiz` | Retrieves personalized questions based on student progress. |
| `POST` | `/api/submit-answer` | Submits a student's answer and updates their adaptive stats. |

## 7. Example API Requests and Responses

### Generate Quiz
**Request:**
```json
{
  "source_id": 1
}
```
**Response:**
```json
{
  "message": "Quiz questions generated successfully",
  "questions_created": 15
}
```

### Submit Answer
**Request:**
```json
{
  "student_id": "STU123",
  "question_id": 45,
  "selected_answer": "Option A"
}
```
**Response:**
```json
{
  "correct": true,
  "correct_answer": "Option A",
  "new_difficulty": "medium",
  "score": 85.0
}
```

## 8. Adaptive Difficulty Logic
The engine monitors student accuracy to ensure an optimal "Flow State" in learning:
- **Starting Point**: Every student begins at the `Easy` level.
- **Promotion**: A correct answer at the current level promotes the student (`Easy` → `Medium` → `Hard`).
- **Demotion**: An incorrect answer reduces the challenge (`Hard` → `Medium` → `Easy`).
- **Fallback Logic**: If the system runs out of questions for a specific difficulty, it automatically falls back to adjacent levels to ensure the quiz continues seamlessly.

## 9. Sample Outputs
The system produces structured JSON questions from unformatted PDF text:
```json
{
  "question": "What is the primary function of mitochondria?",
  "type": "MCQ",
  "options": ["Energy production", "Protein synthesis", "Waste disposal"],
  "answer": "Energy production",
  "difficulty": "medium"
}
```

## 10. Running the Project Locally
Run the development server with auto-reload:
```bash
uvicorn app.main:app --reload --port 8000
```
The API documentation will be available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## 11. Demo Instructions
1. **Upload**: Use the `/upload.html` UI to upload a PDF (e.g., `peblo_pdf_grade3_science_plants_animals.pdf`).
2. **Generate**: Go to `/generate.html`, enter the Source ID, and wait for the LLM to process chunks.
3. **Task Quiz**: Navigate to `/quiz.html`, provide your name and the Source ID to begin the adaptive session.
