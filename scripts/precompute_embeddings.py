# scripts/precompute_embeddings.py
from app.infrastructure.database.sqlalchemy_repository import engine
from app.infrastructure.model.ollama_embedding import embed_text
from sqlalchemy import text

def precompute_embeddings():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT id, category, content FROM knowledge"))

        for row in result.fetchall():
            item_id, category, content = row

            # Stap 1: Definieer de RAG-prefix
            rag_prefix = "search_document: "

            metadata_str = f"Category: {category}. "

            # Combineer de RAG-prefix, metadata en content voor beter prompt en embedding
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
