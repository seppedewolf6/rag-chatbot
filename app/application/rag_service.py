# app/application/rag.py
import numpy as np
from app.application.ollama_embedding import embed_text
from app.infrastructure.database.sqlalchemy_repository import get_context
from app.application.reranker import reranker_instance

TOP_K_GROVE = 6
TOP_K_FINAAL = 3


def cosine(a, b):
    # a en b zijn embedding vectors
    # Cosine similarity meet hoe gelijk twee vectors zijn in richting.
    # hoe dichterbij de embedding van de vraag bij de embedding van een regel ligt, hoe relevanter die regel is.
    a, b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def rag_query(question, game_name, team_number):
    contextdb = get_context(team_number, game_name)

    search_query_text = f"search_query: {question}"
    question_emb = embed_text(search_query_text)

    scored = []
    for item in contextdb:
        text_emb = item['embedding']
        sim = cosine(question_emb, text_emb)
        scored.append((sim, item))

    candidate_items = sorted(scored, key=lambda x: x[0], reverse=True)[:TOP_K_GROVE]
    print(f"[LOG] Here are the results of the cosine similarity: {candidate_items}")

    # Verzamel de pure tekst en metadata van deze 10 kandidaten
    candidate_texts = [item[1]['content'] for item in candidate_items]
    candidate_metadata = [item[1] for item in candidate_items]

    # STAP 2: RERANKING (Nauwkeurige beoordeling met Cross-Encoder)
    # Roep de Reranker aan; deze retourneert [(score, chunk_text), ...] gesorteerd.

    reranked_scores_and_chunks = reranker_instance.rerank(question, candidate_texts)
    print(f"[LOG] scores: {reranked_scores_and_chunks}")

    final_sources = []
    context_text_list = []

    if not reranked_scores_and_chunks:
        return {"context_text": "", "sources": []}

    # STAP 3: FINALE SELECTIE (Selecteer de Top 3 uit de reranked lijst)
    for score, chunk_text in reranked_scores_and_chunks[:TOP_K_FINAAL]:

        # Zoek de volledige metadata (ID, source) van de chunk op (nodig na sortering)
        # We vergelijken de tekst om de oorspronkelijke metadata terug te vinden.
        original_metadata = next(
            (item for item in candidate_metadata if item['content'] == chunk_text),
            None
        )

        if original_metadata:
            context_text_list.append(chunk_text)
            final_sources.append({
                "id": original_metadata['id'],
                "source": original_metadata['source'],
                "content": chunk_text
            })

    context_text = "\n".join(context_text_list)

    # context_text = "\n".join([item["content"] for _, item in candidate_items])
    # final_sources = [
    #     {
    #         "id": item["id"],
    #         "source": item["source"],
    #         "content": item["content"],
    #     }
    #     for _, item in candidate_items
    # ]

    return {
        "context_text": context_text,
        "sources": final_sources
    }
