# app/model.py
import requests
import google.genai as genai
from dotenv import load_dotenv
import os

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

OLLAMA_URL = "http://ollama:11434"

#Omzetten van tekst naar numerieke vectoren met een model genaamd nomic-embed-text van ollama

def embed_text(text):
    resp = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": "nomic-embed-text", "prompt": text},
    )
    data = resp.json()

    # debug print om te checken wat terugkomt
    print("Embedding response:", data)

    # --- Bijgewerkte logica ---
    # 1. Controleer op de directe 'embedding' sleutel (nieuwe Ollama response)
    if "embedding" in data:
        return data["embedding"]

    # 2. Controleer op de 'data' sleutel (oudere/alternatieve Ollama response)
    if "data" in data and len(data["data"]) > 0 and "embedding" in data["data"][0]:
        return data["data"][0]["embedding"]

    # 3. Controleer op een fout
    if "error" in data:
        raise ValueError(f"Ollama embedding error: {data['error']}")

    # Als niets klopt, veroorzaak de generieke fout
    raise ValueError(f"Unexpected embedding response: {data}")

#Call naar lokaal llama model

# def generate_answer(question, context):
#     prompt = f"""
# Je bent een bordspel-assistent.
# Gebruik de volgende regels als context voor de antwoord:
#
# {context}
#
# Dit is de vraag: {question}
# Antwoord duidelijk en gebruik stappen waar nodig.
# """
#     resp = requests.post(
#         f"{OLLAMA_URL}/api/generate",
#         json={"model": "llama3.2:1b", "prompt": prompt, "stream": False},
#         timeout=300
#     )
#     return resp.json()["response"]


#API call naar gemini 2.5

gemini_client = genai.Client(api_key=GEMINI_API_KEY)


def generate_answer_gemini(question: str, context: str):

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
