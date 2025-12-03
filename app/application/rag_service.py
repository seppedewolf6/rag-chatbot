# app/application/rag_service.py
import numpy as np
from app.infrastructure.model.ollama_embedding import embed_text
from app.infrastructure.database.sqlalchemy_repository import get_context

def cosine(a, b):
    # a en b zijn embedding vectors
    # Cosine similarity meet hoe gelijk twee vectors zijn in richting.
    # hoe dichterbij de embedding van de vraag bij de embedding van een regel ligt, hoe relevanter die regel is.
    a, b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def rag_query(question):
    contextdb = get_context()

    question_emb = embed_text(f"search_query: {question}")

    scored = []
    for item in contextdb:
        sim = cosine(question_emb, item["embedding"])
        scored.append((sim, item))

    top_items = sorted(scored, key=lambda x: x[0], reverse=True)[:3]

    context_text = "\n".join([item["content"] for _, item in top_items])
    sources = [
        {
            "id": item["id"],
            "source": item["source"],
            "content": item["content"],
        }
        for _, item in top_items
    ]

    return {
        "context_text": context_text,
        "sources": sources
    }
