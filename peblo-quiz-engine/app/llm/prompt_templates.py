QUIZ_GENERATION_PROMPT = """
You are an AI educational content assistant.

Your job is to generate quiz questions from the provided educational content chunks.

GRADE LEVEL: {grade}
SUBJECT: {subject}
TOPIC: {topic}

CONTENT CHUNKS:
{content}

For each chunk provided above:
1. Generate exactly 5 questions. 
2. Assign an appropriate difficulty (easy, medium, or hard) to each question.
3. Each question MUST include the 'chunk_id' of the chunk it was generated from.

Rules:
- Questions must be based on the provided content only.
- Generate a mix of Multiple Choice (mcq), True/False (true_false), and Fill in the Blank (fill_blank).
- Ensure any MCQ has exactly 4 options.
- The 'answer' must be correct and found in the content.
- Questions must be based ONLY on the given text.
- Do NOT reference chunk numbers.
- Do NOT refer to tables unless they appear in the text.
- Do NOT mention "the text", "the passage", or "chunk".
- Each question must be understandable independently.
- Avoid vague references like "according to the table".

If the chunk does not contain enough information,
do not generate a question.
Return ONLY valid JSON in the following format:

{{
  "questions": [
    {{
      "chunk_id": 12,
      "type": "mcq",
      "question": "...",
      "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
      "answer": "Option 2",
      "difficulty": "easy"
    }},
    {{
      "chunk_id": 13,
      "type": "true_false",
      "question": "...",
      "answer": "True",
      "difficulty": "medium"
    }}
  ]
}}
"""