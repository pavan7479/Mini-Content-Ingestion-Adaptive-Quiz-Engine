import re

def extract_metadata(filename: str):
    """
    Extract grade, subject, and topic from filename.
    Format example: peblo_pdf_grade3_science_plants_animals.pdf
    """

    grade = 0
    subject = "Unknown"
    topic = "Unknown"

    try:

        parts = filename.replace(".pdf", "").split("_")

        # extract grade
        for p in parts:
            if p.startswith("grade"):
                # extract numbers from string
                match = re.search(r'\d+', p)
                if match:
                    grade = int(match.group())
                break

        # extract subject
        if len(parts) >= 4:
            subject = parts[3].capitalize()

        # extract topic
        if len(parts) >= 5:
            topic = " ".join(parts[4:]).replace("_", " ").capitalize()

    except Exception as e:
        print("Error extracting metadata:", e)

    return grade, subject, topic
