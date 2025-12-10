# tests/test_ollama_embedding_functions.py

import pytest
from unittest.mock import patch, MagicMock
from requests.exceptions import ConnectionError
from app.application.ollama_llm import answer, create_meta_data


def test_answer_success():
    """Test dat answer correct de response teruggeeft."""
    question = "Wat zijn de regels van schaken?"
    context = "Schaken is een bordspel voor 2 spelers."

    mock_resp = MagicMock()
    mock_resp.json.return_value = {"response": "Dit zijn de regels van schaken."}

    with patch("requests.post", return_value=mock_resp) as mock_post:
        result = answer(question, context)
        assert result == "Dit zijn de regels van schaken."
        mock_post.assert_called_once()
        called_json = mock_post.call_args[1]["json"]
        assert question in called_json["prompt"]
        assert context in called_json["prompt"]

def test_answer_connection_error():
    """Test dat answer een ConnectionError doorgeeft."""
    question = "Vraag?"
    context = "Context..."

    with patch("requests.post", side_effect=ConnectionError("Server niet bereikbaar")):
        with pytest.raises(ConnectionError, match="Server niet bereikbaar"):
            answer(question, context)

def test_create_meta_data_success():
    """Test dat create_meta_data correct de response teruggeeft."""
    firstpage = "Titel van het document\nIntroductie tekst..."
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"response": "Titel van het document"}

    with patch("requests.post", return_value=mock_resp) as mock_post:
        result = create_meta_data(firstpage)
        assert result == "Titel van het document"
        mock_post.assert_called_once()
        called_json = mock_post.call_args[1]["json"]
        assert firstpage in called_json["prompt"]

def test_create_meta_data_connection_error():
    """Test dat create_meta_data een ConnectionError doorgeeft."""
    firstpage = "Titel document"

    with patch("requests.post", side_effect=ConnectionError("Server niet bereikbaar")):
        with pytest.raises(ConnectionError, match="Server niet bereikbaar"):
            create_meta_data(firstpage)
