# app/infrastructure/model/ollama_embedding.py
import requests

OLLAMA_URL = "http://ollama:11434"


def embed_text(text: str):
    """Generate text embeddings using the Ollama embedding model."""
    resp = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": "nomic-embed-text", "prompt": text},
    )

    data = resp.json()

    # Standard embedding
    if "embedding" in data:
        return data["embedding"]

    # Legacy format
    if "data" in data and len(data["data"]) > 0 and "embedding" in data["data"][0]:
        return data["data"][0]["embedding"]

    # Error message from Ollama
    if "error" in data:
        raise ValueError(f"Ollama embedding error: {data['error']}")

    raise ValueError(f"Unexpected embedding response: {data}")
