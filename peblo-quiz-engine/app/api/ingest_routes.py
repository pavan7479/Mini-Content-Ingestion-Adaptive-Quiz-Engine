import os
import shutil
from fastapi import APIRouter, UploadFile, File
from app.database import SessionLocal
from app.services.ingestion_service import ingest_pdf

router = APIRouter()

UPLOAD_DIR = "data/uploaded_pdfs"

os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    print(f"DEBUG: Received ingestion request for file: {file.filename}")

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    # save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    db = SessionLocal()

    try:
        print(f"DEBUG: Starting PDF ingestion service for {file_path}")
        result = ingest_pdf(db, file_path)
        print(f"DEBUG: Ingestion successful for {file_path}")
        return {
            "message": "PDF ingested successfully",
            "data": result
        }
    finally:
        db.close()