# tests/test_ollama_embedding.py

import pytest
from unittest.mock import patch
from app.application.ollama_embedding import embed_text


# -------------------------------------------------------------------------
# FIXTURE: patch requests.post één keer voor alle tests
# -------------------------------------------------------------------------
@pytest.fixture
def mock_post():
    with patch("app.application.ollama_embedding.requests.post") as mock_post, \
         patch("app.application.ollama_embedding.OLLAMA_URL", "http://fake-url"):
        yield mock_post


# -------------------------------------------------------------------------
# TESTS
# -------------------------------------------------------------------------

def test_embed_text_direct_embedding(mock_post):
    """Return embedding wanneer response key 'embedding' aanwezig is."""
    # ARRANGE
    mock_post.return_value.json.return_value = {"embedding": [0.1, 0.2, 0.3]}

    # ACT
    result = embed_text("test text")

    # ASSERT
    assert result == [0.1, 0.2, 0.3]


def test_embed_text_data_field(mock_post):
    """Return embedding uit 'data'[0] wanneer 'embedding' key direct ontbreekt."""
    # ARRANGE
    mock_post.return_value.json.return_value = {"data": [{"embedding": [0.4, 0.5, 0.6]}]}

    # ACT
    result = embed_text("test text")

    # ASSERT
    assert result == [0.4, 0.5, 0.6]


def test_embed_text_error_field(mock_post):
    """Raise ValueError bij aanwezigheid van 'error' key."""
    # ARRANGE
    mock_post.return_value.json.return_value = {"error": "Some embedding error"}

    # ACT + ASSERT
    with pytest.raises(ValueError, match="Ollama embedding error: Some embedding error"):
        embed_text("test text")


def test_embed_text_unexpected_response(mock_post):
    """Raise ValueError bij een onverwachte response structuur."""
    # ARRANGE
    mock_post.return_value.json.return_value = {"unexpected_key": 123}

    # ACT + ASSERT
    with pytest.raises(ValueError, match="Unexpected embedding response: .*"):
        embed_text("test text")
