# app/application/gemini_llm.py
import google.genai as genai
from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from environment variables")

gemini_client = genai.Client(api_key=GEMINI_API_KEY)


def answer_gemini(question: str, context: str) -> str:
    # Maak de gestructureerde prompt aan, inclusief de rol en context.
    prompt = f"""
    You are a board game assistant.
    Use the following rules as context for your answer. Base your answer strictly on this context:

    {context}

    This is the user's question: {question}
    Answer clearly and use steps where necessary.
    """

    response = gemini_client.models.generate_content(
        model="gemma-3-4b-it",
        contents=prompt
    )

    return response.text


def create_meta_data_gemini(firstpage: str):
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

    response = gemini_client.models.generate_content(
        model="gemma-3-4b-it",
        contents=prompt
    )

    return response.text

def answer_stream_gemini(question: str, context: str):
    prompt = f"""
    You are a board game assistant.
    Use the following rules as context for your answer. Base your answer strictly on this context:

    {context}

    This is the user's question: {question}
    Answer clearly and use steps where necessary.
    """

    # Gebruik generate_content_stream voor streaming
    responses = gemini_client.models.generate_content_stream(
        model="gemma-3-4b-it",
        contents=prompt
    )

    for response in responses:
        if response.text:
            yield response.text
