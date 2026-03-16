import json
import re
import time
from sqlalchemy.orm import Session

from app.models.models import Chunk, Question, Source
from app.llm.gemini_client import get_llm
from app.llm.prompt_templates import QUIZ_GENERATION_PROMPT


def generate_questions_for_source(db: Session, source_id: int):
    """
    Generate quiz questions for all chunks belonging to a source using batching and rate limiting.
    """

    # Fetch source metadata
    source = db.query(Source).filter(Source.id == source_id).first()

    if not source:
        raise ValueError("Source not found")

    grade = source.grade
    subject = source.subject
    topic = source.topic

    # Fetch chunks
    chunks = db.query(Chunk).filter(Chunk.source_id == source_id).all()

    if not chunks:
        raise ValueError("No chunks found for this source")

    llm = get_llm()
    total_questions = 0
    batch_size = 3

    # Process chunks in batches
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        print(f"Generating questions for batch: {[c.id for c in batch]}")

        # Label each chunk in the prompt
        formatted_content = ""
        for chunk in batch:
            formatted_content += f"CHUNK_ID: {chunk.id}\nTEXT:\n{chunk.text}\n\n"

        # Retry logic for 429 errors
        max_retries = 3
        retry_count = 0
        success = False

        while retry_count < max_retries and not success:
            try:
                prompt = QUIZ_GENERATION_PROMPT.format(
                    grade=grade,
                    subject=subject,
                    topic=topic,
                    content=formatted_content
                )

                response = llm.invoke(prompt)
                raw_output = response.content
                questions = parse_llm_output(raw_output)

                # Store questions (they now contain their own chunk_id from the LLM)
                total_questions += store_questions(db, questions)
                success = True
                
                # Rate limiting: wait between batch requests
                if i + batch_size < len(chunks):
                    print("Sleeping for 2 seconds to avoid rate limits...")
                    time.sleep(2)

            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "ResourceExhausted" in error_msg:
                    retry_count += 1
                    wait_time = 5 # Fixed wait time as per "don't add backoff" instruction
                    print(f"Rate limit hit (429). Retrying in {wait_time} seconds (Attempt {retry_count}/{max_retries})...")
                    time.sleep(wait_time)
                else:
                    # Exception instead of sudden crash as per user feedback
                    print(f"Failed to process batch {[c.id for c in batch]}: {e}")
                    break # Break retry loop for non-retryable errors

    return total_questions


def parse_llm_output(output: str):
    """
    Extract JSON questions from LLM output.
    """

    if not output:
        raise ValueError("LLM returned empty response")

    output = output.strip()

    # Remove markdown formatting if present
    output = re.sub(r"```json", "", output)
    output = re.sub(r"```", "", output)

    # Extract JSON block
    match = re.search(r"\{.*\}", output, re.DOTALL)

    if not match:
        raise ValueError("No JSON found in LLM response")

    json_str = match.group(0)

    try:
        data = json.loads(json_str)
    except json.JSONDecodeError:
        # Try to fix truncated JSON or common formatting issues if necessary
        # For now, just raise the error to be caught by the batch loop
        raise ValueError("Failed to parse LLM response as JSON")

    if "questions" not in data:
        raise ValueError("Invalid JSON format from LLM: 'questions' key missing")

    return data["questions"]


def store_questions(db: Session, questions):
    """
    Store generated questions in database.
    """

    count = 0

    for q in questions:

        try:
            chunk_id = q.get("chunk_id")
            if not chunk_id:
                print(f"Skipping question due to missing chunk_id: {q.get('question')[:30]}...")
                continue

            question_obj = Question(
                chunk_id=chunk_id,
                question=q.get("question"),
                type=q.get("type"),
                options=q.get("options"),
                answer=q.get("answer"),
                difficulty=q.get("difficulty", "medium")
            )

            db.add(question_obj)
            count += 1

        except Exception as e:
            print(f"Error storing question: {e}")
            continue

    db.commit()

    return count
