# tests/test_rag.py
import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from unittest.mock import patch, MagicMock
import numpy as np

from app.application.rag_service import cosine, rag_query


def test_cosine_basic():
    """Check dat de cosine functie werkt voor eenvoudige vectors."""
    # ARRANGE
    a = [1, 0, 0]
    b = [0, 1, 0]
    # ACT
    sim = cosine(a, b)
    # ASSERT
    assert np.isclose(sim, 0.0)


def test_cosine_same_vector():
    """Check dat cosine van een vector met zichzelf 1 is."""
    a = [1, 2, 3]
    sim = cosine(a, a)
    assert np.isclose(sim, 1.0)


@patch("app.application.rag_service.get_context")
@patch("app.application.rag_service.embed_text")
@patch("app.application.rag_service.reranker_instance.rerank")
def test_rag_query_success(mock_rerank, mock_embed, mock_get_context):
    """Test rag_query happy path met mock data voor 'chess'."""
    # ARRANGE
    question = "Wat zijn de regels van Chess?"
    game_name = "chess"
    team_number = 1

    mock_get_context.return_value = [
        {"id": 1, "source": "doc1", "content": "Chess regels 1", "metadata": "team 1", "embedding": [0.1, 0.2]},
        {"id": 2, "source": "doc2", "content": "Chess regels 2", "metadata": "team 1", "embedding": [0.2, 0.1]},
    ]

    mock_embed.return_value = [0.1, 0.2]

    mock_rerank.return_value = [
        (0.99, "Chess regels 1"),
        (0.95, "Chess regels 2")
    ]

    # ACT
    result = rag_query(question, game_name, team_number)

    # ASSERT
    assert "context_text" in result
    assert "sources" in result
    assert len(result["sources"]) == 2
    assert result["sources"][0]["id"] == 1
    assert result["sources"][1]["id"] == 2


@patch("app.application.rag_service.get_context")
@patch("app.application.rag_service.embed_text")
@patch("app.application.rag_service.reranker_instance.rerank")
def test_rag_query_no_matching_context(mock_rerank, mock_embed, mock_get_context):
    """Test rag_query unhappy path waarbij de context leeg is."""
    # ARRANGE
    question = "Onbekende vraag"
    game_name = "chess"
    team_number = 1

    mock_get_context.return_value = []

    mock_embed.return_value = [0.0, 0.0]
    mock_rerank.return_value = []

    # ACT
    result = rag_query(question, game_name, team_number)

    # ASSERT
    assert result["context_text"] == ""
    assert result["sources"] == []


@patch("app.application.rag_service.get_context")
@patch("app.application.rag_service.embed_text")
@patch("app.application.rag_service.reranker_instance.rerank")
def test_rag_query_empty_rerank(mock_rerank, mock_embed, mock_get_context):
    """Test dat rag_query correct een lege output returned als er geen reranked chunks zijn."""
    # ARRANGE
    question = "Vraag zonder context"
    game_name = "chess"
    team_number = 1

    mock_get_context.return_value = []

    mock_embed.return_value = [0.0, 0.0]

    mock_rerank.return_value = []

    # ACT
    result = rag_query(question, game_name, team_number)

    # ASSERT
    assert result == {"context_text": "", "sources": []}
