# app/application/ollama_embedding.py
import os
import requests

OLLAMA_URL = os.getenv("OLLAMA_BASE_URL")

#Omzetten van tekst naar numerieke vectoren met een model genaamd nomic-embed-text van ollama
def embed_text(text: str):
    """Generate text embeddings using the Ollama embedding model."""

    if not OLLAMA_URL:
        raise ValueError("OLLAMA_BASE_URL is niet ingesteld")

    try:
        resp = requests.post(
            f"{OLLAMA_URL}/api/embeddings",
            json={"model": "nomic-embed-text", "prompt": text},
        )
        resp.raise_for_status()
    except requests.exceptions.HTTPError as err:
        raise ConnectionError(f"Kan geen verbinding maken met Ollama op {OLLAMA_URL}: {e}")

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

