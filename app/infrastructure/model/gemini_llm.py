# app/infrastructure/model/gemini_llm.py
import google.genai as genai
from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from environment variables")

gemini_client = genai.Client(api_key=GEMINI_API_KEY)


def generate_answer_gemini(question: str, context: str) -> str:
    """Generate an AI response using Gemini with RAG context."""
    prompt = f"""
Je bent een bordspel-assistent.
Gebruik de volgende regels als context:

{context}

Vraag: {question}
"""

    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text
