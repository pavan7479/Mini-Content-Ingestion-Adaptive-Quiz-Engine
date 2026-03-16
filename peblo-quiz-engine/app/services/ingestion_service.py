import os
from langchain_community.document_loaders import PyMuPDFLoader
from app.services.chunk_service import chunk_documents
from app.models.models import Source, Chunk
from app.utils.metadata_parser import extract_metadata


def ingest_pdf(db, file_path: str):

    # extract filename
    filename = os.path.basename(file_path)

    # extract metadata
    grade, subject, topic = extract_metadata(filename)

    # load pdf
    loader = PyMuPDFLoader(file_path)
    docs = loader.load()

    # chunk documents
    chunks = chunk_documents(docs)

    # create source record
    source = Source(
        filename=filename,
        grade=grade,
        subject=subject,
        topic=topic
    )

    db.add(source)
    db.commit()
    db.refresh(source)

    # store chunks
    chunk_count = 0
    for i, c in enumerate(chunks):
        chunk = Chunk(source_id=source.id, chunk_index=i, text=c.page_content)
        db.add(chunk)
        chunk_count += 1
    
    db.commit()

    return {
        "source_id": source.id,
        "documents": len(docs),
        "chunks_stored": chunk_count,
        "grade": grade,
        "subject": subject,
        "topic": topic
    }