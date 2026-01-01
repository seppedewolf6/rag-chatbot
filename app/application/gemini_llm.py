# app/application/gemini_llm.py
import google.genai as genai
from dotenv import load_dotenv
import os

load_dotenv()

_gemini_client = None

def get_gemini_client():
    """Zorgt ervoor dat de client pas wordt aangemaakt als hij nodig is."""
    global _gemini_client
    if _gemini_client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY ontbreekt. Stel deze in om Gemini te gebruiken.")
        _gemini_client = genai.Client(api_key=api_key)
    return _gemini_client


def answer_gemini(question: str, context: str) -> str:
    # Maak de gestructureerde prompt aan, inclusief de rol en context.
    client = get_gemini_client()

    prompt = f"""
    You are a board game assistant.
    Use the following rules as context for your answer. Base your answer strictly on this context:

    {context}

    This is the user's question: {question}
    Answer clearly and use steps where necessary.
    """

    response = client.models.generate_content(
        model="gemma-3-4b-it",
        contents=prompt
    )

    return response.text


def create_meta_data_gemini(firstpage: str):
    client = get_gemini_client()


    prompt = f"""
    You are a smart assistant that generates metadata.
    Strictly use the following text as context:

    {firstpage}

    Question: What is the title of this document?
    Provide only the topic, no explanation.
    If the team number is present, include it in the answer.
    If the document is about the platform, then you must include the word "general" in the answer.

    Output format:
    <Title> or <Title> (general)
    """

    response = client.models.generate_content(
        model="gemma-3-4b-it",
        contents=prompt
    )

    return response.text

def answer_stream_gemini(question: str, context: str):
    client = get_gemini_client()


    prompt = f"""
    You are a board game assistant.
    Use the following rules as context for your answer. Base your answer strictly on this context:

    {context}

    This is the user's question: {question}
    Answer clearly and use steps where necessary.
    """

    # Gebruik generate_content_stream voor streaming
    responses = client.models.generate_content_stream(
        model="gemma-3-4b-it",
        contents=prompt
    )

    for response in responses:
        if response.text:
            yield response.text
