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
    Je bent een bordspel-assistent.
    Gebruik de volgende regels als context voor je antwoord. Baseer je antwoord strikt op deze context:

    {context}

    Dit is de vraag van de gebruiker: {question}
    Antwoord duidelijk en gebruik stappen waar nodig.
    """

    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",  # Een snel en capabel model voor deze taak
        contents=prompt
    )

    return response.text


def create_meta_data(firstpage: str):
    prompt = f"""
    Je bent een slimme assistent die metadata genereert.
    Gebruik strikt de volgende tekst als context:
    
    {firstpage}
    
    Vraag: Wat is het korte onderwerp of de titel van dit document? 
    Beperk je antwoord tot maximaal 5 woorden. Geef alleen het onderwerp, geen uitleg.
    Als de teamnummer aanwezig is, dan geef je die ook mee met de antwoord.
    """

    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",  # Een snel en capabel model voor deze taak
        contents=prompt
    )

    return response.text
