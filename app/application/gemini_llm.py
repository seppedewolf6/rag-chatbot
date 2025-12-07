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
    # Maak de gestructureerde prompt aan, inclusief de rol en context.
    prompt = f"""
    You are a board game assistant.
    Use the following rules as context for your answer. Base your answer strictly on this context:

    {context}

    This is the user's question: {question}
    Answer clearly and use steps where necessary.
    """

    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",  # Een snel en capabel model voor deze taak
        contents=prompt
    )

    return response.text


def create_meta_data(firstpage: str):
    prompt = f"""
    You are a smart assistant that generates metadata.
    Strictly use the following text as context:
    
    {firstpage}
    
    Question: What is the short topic or title of this document? 
    Provide only the topic, no explanation.
    If the team number is present, include it in the answer. 
    If the text is about a platform, then include the word "general" in the answer.
    """

    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",  # Een snel en capabel model voor deze taak
        contents=prompt
    )

    return response.text
