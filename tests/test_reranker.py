# tests/test_reranker.py

import pytest
from unittest.mock import MagicMock, patch
from app.application.reranker import Reranker


# -------------------------------------------------------------------------
# FIXTURE: Patch CrossEncoder centraal voor alle tests
# -------------------------------------------------------------------------
@pytest.fixture
def mock_cross_encoder():
    with patch("app.application.reranker.CrossEncoder") as MockClass:
        mock_instance = MagicMock()
        MockClass.return_value = mock_instance
        yield mock_instance


# -------------------------------------------------------------------------
# TESTS
# -------------------------------------------------------------------------

def test_rerank_scores_sorted(mock_cross_encoder):
    """Test dat rerank scores correct berekent en sorteert."""
    # ARRANGE
    question = "Wat zijn de regels van schaken?"
    chunks = ["Chunk A", "Chunk B", "Chunk C"]
    mock_cross_encoder.predict.return_value = [0.2, 0.8, 0.5]

    reranker = Reranker(model_name="dummy-model")

    # ACT
    result = reranker.rerank(question, chunks)

    # ASSERT
    expected = [(0.8, "Chunk B"), (0.5, "Chunk C"), (0.2, "Chunk A")]
    assert result == expected

    mock_cross_encoder.predict.assert_called_once()

    # controleer input naar predict()
    passed_pairs = mock_cross_encoder.predict.call_args[0][0]
    assert passed_pairs == [
        [question, "Chunk A"],
        [question, "Chunk B"],
        [question, "Chunk C"],
    ]


def test_rerank_empty_chunks(mock_cross_encoder):
    """Test rerank met lege chunks lijst retourneert lege lijst."""
    # ARRANGE
    question = "Vraag"
    chunks = []
    mock_cross_encoder.predict.return_value = []

    reranker = Reranker(model_name="dummy-model")

    # ACT
    result = reranker.rerank(question, chunks)

    # ASSERT
    assert result == []
    mock_cross_encoder.predict.assert_called_once_with([], convert_to_tensor=False)
