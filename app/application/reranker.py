# app/application/reranker.py
from sentence_transformers import CrossEncoder


class Reranker:
    def __init__(self, model_name: str = 'cross-encoder/ms-marco-MiniLM-L6-v2'):
        # Laad het model slechts één keer in het geheugen bij initialisatie
        print(f"[LOG] Laden van Reranker model: {model_name}...")
        self.model = CrossEncoder(model_name)
        print("[LOG] Reranker model geladen.")

    def rerank(self, question: str, chunks: list[str]) -> list[tuple[float, str]]:
        """
        Berekent de relevantiescore voor elke chunk t.o.v. de vraag.
        Retourneert een lijst van (score, chunk_tekst).
        """
        # Creëer paren van de vraag en elke kandidaat-chunk
        pairs = [[question, chunk] for chunk in chunks]

        # Voer de inferentie uit: dit retourneert een lijst met relevantiescores
        scores = self.model.predict(pairs, convert_to_tensor=False)
        print("[LOG] Reranker model de scores berekent.")

        # Combineer scores met chunks en sorteer
        scored_chunks = list(zip(scores, chunks))
        scored_chunks.sort(key=lambda x: x[0], reverse=True)

        return scored_chunks


# Initialiseer de Reranker bij de start van de applicatie
reranker_instance = Reranker()