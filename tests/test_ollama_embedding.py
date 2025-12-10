import pytest
from unittest.mock import patch
from app.application.ollama_embedding import embed_text

def test_embed_text_direct_embedding():
    """Return embedding wanneer response key 'embedding' aanwezig is."""
    mock_response = {"embedding": [0.1, 0.2, 0.3]}
    with patch("requests.post") as mock_post:
        mock_post.return_value.json.return_value = mock_response
        result = embed_text("test text")
        assert result == [0.1, 0.2, 0.3]

def test_embed_text_data_field():
    """Return embedding uit 'data'[0] wanneer 'embedding' key direct ontbreekt."""
    mock_response = {"data": [{"embedding": [0.4, 0.5, 0.6]}]}
    with patch("requests.post") as mock_post:
        mock_post.return_value.json.return_value = mock_response
        result = embed_text("test text")
        assert result == [0.4, 0.5, 0.6]

def test_embed_text_error_field():
    """Raise ValueError bij aanwezigheid van 'error' key."""
    mock_response = {"error": "Some embedding error"}
    with patch("requests.post") as mock_post:
        mock_post.return_value.json.return_value = mock_response
        with pytest.raises(ValueError, match="Ollama embedding error: Some embedding error"):
            embed_text("test text")

def test_embed_text_unexpected_response():
    """Raise ValueError bij een onverwachte response structuur."""
    mock_response = {"unexpected_key": 123}
    with patch("requests.post") as mock_post:
        mock_post.return_value.json.return_value = mock_response
        with pytest.raises(ValueError, match="Unexpected embedding response: .*"):
            embed_text("test text")
