import os
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'

import pytest
from unittest.mock import patch
import numpy as np

from app.application.rag_service import rag_query

# Mock van context voor Tic Tac Toe
@pytest.fixture
def mock_context():
    return [
        {"id": 1, "source": "tictactoe_rules.pdf", "content": "Win door 3 op een rij te maken", "metadata": "meta1", "embedding": [1,0,0]},
        {"id": 2, "source": "tictactoe_rules.pdf", "content": "Beurt wisselen na elke zet", "metadata": "meta2", "embedding": [0.5,0.5,0]},
        {"id": 3, "source": "tictactoe_rules.pdf", "content": "Bord is 3x3 vakjes", "metadata": "meta3", "embedding": [0,1,0]},
    ]

@pytest.fixture
def mock_get_context(mock_context):
    with patch("app.application.rag_service.get_context", return_value=mock_context) as mock_db:
        yield mock_db

@pytest.fixture
def mock_embed_text():
    with patch("app.application.rag_service.embed_text", return_value=[1,0,0]) as mock_embed:
        yield mock_embed

@pytest.fixture
def mock_context_empty():
    return []

@pytest.fixture
def mock_get_context_empty(mock_context_empty):
    with patch("app.application.rag_service.get_context", return_value=mock_context_empty) as mock_db:
        yield mock_db

@pytest.fixture
def mock_embed_text_fail():
    with patch("app.application.rag_service.embed_text", side_effect=Exception("Embedding failed")) as mock_embed:
        yield mock_embed

@pytest.fixture
def mock_get_context_fail():
    with patch("app.application.rag_service.get_context", side_effect=Exception("DB error")) as mock_db:
        yield mock_db

@pytest.fixture
def mock_context_zero_scores():
    return [
        {"id": 1, "source": "file1", "content": "chunk X", "embedding": [0,0,1]},
        {"id": 2, "source": "file2", "content": "chunk Y", "embedding": [0,0,1]},
    ]

@pytest.fixture
def mock_get_context_zero_scores(mock_context_zero_scores):
    with patch("app.application.rag_service.get_context", return_value=mock_context_zero_scores) as mock_db:
        yield mock_db

# Test rag_query met Tic Tac Toe
def test_rag_query_tictactoe(mock_get_context, mock_embed_text):
    result = rag_query(question="Hoe win je bij Tic Tac Toe?", game_name="Tic Tac Toe", team_number=1)

    # Controleer dat de mocks correct zijn aangeroepen
    mock_get_context.assert_called_once_with(1, "Tic Tac Toe")
    mock_embed_text.assert_called_once_with("search_query: Hoe win je bij Tic Tac Toe?")

    # Controleer output: ranking op basis van embeddings
    assert [s["content"] for s in result["sources"]] == [
        "Win door 3 op een rij te maken",
        "Beurt wisselen na elke zet",
        "Bord is 3x3 vakjes"
    ]
    # Controleer context_text concatenatie
    assert result["context_text"] == (
        "Win door 3 op een rij te maken\n"
        "Beurt wisselen na elke zet\n"
        "Bord is 3x3 vakjes"
    )

def test_rag_query_empty_context(mock_get_context_empty, mock_embed_text):
    result = rag_query(
        question="Hoe win je bij Tic Tac Toe?",
        game_name="Tic Tac Toe",
        team_number=1
    )

    # Controleer dat get_context correct is aangeroepen
    mock_get_context_empty.assert_called_once_with(1, "Tic Tac Toe")
    # Controleer dat embed_text correct is aangeroepen
    mock_embed_text.assert_called_once_with("search_query: Hoe win je bij Tic Tac Toe?")

    # Output moet leeg zijn
    assert result["sources"] == []
    assert result["context_text"] == ""

def test_rag_query_embed_failure(mock_get_context, mock_embed_text_fail):
    with pytest.raises(Exception, match="Embedding failed"):
        rag_query("Vraag", "Tic Tac Toe", 1)

def test_rag_query_db_failure(mock_get_context_fail, mock_embed_text):
    with pytest.raises(Exception, match="DB error"):
        rag_query("Vraag", "Tic Tac Toe", 1)

def test_rag_query_empty_question(mock_get_context, mock_embed_text):
    result = rag_query("", "Tic Tac Toe", 1)
    assert isinstance(result, dict)
    assert "context_text" in result
    assert "sources" in result

def test_rag_query_zero_scores(mock_get_context_zero_scores, mock_embed_text):
    result = rag_query("Vraag", "Tic Tac Toe", 1)
    # Output moet nog steeds correct zijn, ook al zijn alle scores 0
    assert len(result["sources"]) == 2