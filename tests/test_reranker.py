# tests/test_reranker.py

import pytest
from unittest.mock import patch, MagicMock
from app.application.reranker import Reranker

def test_rerank_scores_sorted():
    """Test dat rerank scores correct berekent en sorteert."""
    question = "Wat zijn de regels van schaken?"
    chunks = ["Chunk A", "Chunk B", "Chunk C"]

    mock_scores = [0.2, 0.8, 0.5]

    with patch("app.application.reranker.CrossEncoder") as MockCrossEncoder:
        mock_model_instance = MagicMock()
        mock_model_instance.predict.return_value = mock_scores
        MockCrossEncoder.return_value = mock_model_instance

        reranker = Reranker(model_name="dummy-model")
        result = reranker.rerank(question, chunks)

        expected = [(0.8, "Chunk B"), (0.5, "Chunk C"), (0.2, "Chunk A")]
        assert result == expected

        mock_model_instance.predict.assert_called_once()
        called_pairs = mock_model_instance.predict.call_args[0][0]
        assert called_pairs == [[question, "Chunk A"], [question, "Chunk B"], [question, "Chunk C"]]

def test_rerank_empty_chunks():
    """Test rerank met lege chunks lijst retourneert lege lijst."""
    question = "Vraag"
    chunks = []

    with patch("app.application.reranker.CrossEncoder") as MockCrossEncoder:
        mock_model_instance = MagicMock()
        mock_model_instance.predict.return_value = []
        MockCrossEncoder.return_value = mock_model_instance

        reranker = Reranker(model_name="dummy-model")
        result = reranker.rerank(question, chunks)

        assert result == []
        mock_model_instance.predict.assert_called_once_with([], convert_to_tensor=False)
