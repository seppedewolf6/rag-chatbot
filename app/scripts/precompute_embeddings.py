# scripts/precompute_embeddings.py
from app.db import engine
from app.model import embed_text
from sqlalchemy import text

def precompute_embeddings():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT id, type, game_name, content FROM knowledge"))

        for row in result.fetchall():
            item_id, item_type, game_name, content = row

            # Stap 1: Definieer de RAG-prefix
            rag_prefix = "search_document: "

            metadata_parts = []
            metadata_parts.append(f"Type: {item_type}.")

            if item_type == "game" and game_name:
                metadata_parts.append(f"Game: {game_name}.")

            # Stap 2: Combineer de metadata en content
            metadata_str = " ".join(metadata_parts)

            # **DE VERANDERING:** Combineer de RAG-prefix, metadata en content
            text_to_embed = f"{rag_prefix}{metadata_str}Content: {content}"

            emb = embed_text(text_to_embed)

            conn.execute(
                text("UPDATE knowledge SET embedding = :emb WHERE id = :id"),
                {"emb": emb, "id": item_id}
            )

        conn.commit()

    print("Alle knowledge embeddings opnieuw berekend.")

if __name__ == "__main__":
    precompute_embeddings()
