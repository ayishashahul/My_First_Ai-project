import json
import httpx

from fastapi import HTTPException

from app.config import settings
from app.models import StudyPack


# Instructions given to the AI model
PROMPT = """
You are a careful AI study assistant.
Use only the information provided in the notes.

Return valid JSON only.

The JSON must contain these five keys:

1. summary: A short summary of the notes.
2. key_points: A list of 3 to 6 important points (strings).
3. flashcards: A list of exactly 3 objects.
   Each object must contain:
   - question
   - answer
4. quiz_questions: A list of exactly 3 questions (strings).
5. confidence_note: A short note explaining that the content
   was generated from the supplied notes.

Do not invent facts.
Do not include Markdown formatting.
Do not add text outside the JSON.

Study notes:
{notes}
"""


# Generate study material using Ollama
async def generate_pack(content: str) -> StudyPack:

    payload = {
        "model": settings.ollama_model,
        "prompt": PROMPT.format(notes=content),
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0.2
        }
    }

    try:

        # Connect to Ollama
        async with httpx.AsyncClient(timeout=90) as client:

            response = await client.post(
                settings.ollama_url,
                json=payload
            )

            response.raise_for_status()

        # Extract AI response
        ai_result = response.json()["response"]

        # Convert JSON text into Python dictionary
        data = json.loads(ai_result)

        # Ensure required fields exist
        data.setdefault("summary", "Summary unavailable.")

        data.setdefault("key_points", [])

        data.setdefault("flashcards", [])

        data.setdefault("quiz_questions", [])

        data.setdefault(
            "confidence_note",
            "Generated from the supplied study notes. Verify important facts."
        )

        # Convert quiz objects into strings if necessary
        data["quiz_questions"] = [
            q["question"] if isinstance(q, dict) else q
            for q in data["quiz_questions"]
        ]

        # Validate the AI response
        study_pack = StudyPack.model_validate(data)

        return study_pack

    except Exception as exc:

        print("ACTUAL OLLAMA ERROR:", repr(exc))

        raise HTTPException(
            status_code=502,
            detail="Local AI could not generate a valid study pack."
        ) from exc