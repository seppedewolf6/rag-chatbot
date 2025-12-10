# tests/test_gemini_llm.py

import pytest
from unittest.mock import patch, MagicMock
from app.application.gemini_llm import generate_answer_gemini, create_meta_data


def test_generate_answer_gemini_returns_text():
    """Test dat generate_answer_gemini de text van de API teruggeeft."""
    question = "Wat zijn de regels van schaken?"
    context = "Schaken is een bordspel voor 2 spelers."

    mock_response = MagicMock()
    mock_response.text = "Dit zijn de regels van schaken."

    with patch("app.application.gemini_llm.gemini_client") as mock_client:
        mock_client.models.generate_content.return_value = mock_response

        result = generate_answer_gemini(question, context)
        assert result == "Dit zijn de regels van schaken."
        mock_client.models.generate_content.assert_called_once()
        called_args = mock_client.models.generate_content.call_args[1]
        assert "model" in called_args
        assert called_args["model"] == "gemma-3-4b-it"
        assert context in called_args["contents"]
        assert question in called_args["contents"]

def test_generate_answer_gemini_connection_error():
    """Test dat een verbinding/fout met het model correct wordt afgehandeld."""
    question = "Wat zijn de regels van schaken?"
    context = "Schaken is een bordspel voor 2 spelers."

    with patch("app.application.gemini_llm.gemini_client") as mock_client:
        mock_client.models.generate_content.side_effect = ConnectionError("Model niet beschikbaar")

        with pytest.raises(ConnectionError, match="Model niet beschikbaar"):
            generate_answer_gemini(question, context)


def test_create_meta_data_returns_text():
    """Test dat create_meta_data de text van de API teruggeeft."""
    firstpage = "Titel van het document\nIntroductie tekst..."

    mock_response = MagicMock()
    mock_response.text = "Titel van het document"

    with patch("app.application.gemini_llm.gemini_client") as mock_client:
        mock_client.models.generate_content.return_value = mock_response

        result = create_meta_data(firstpage)
        assert result == "Titel van het document"

        mock_client.models.generate_content.assert_called_once()
        called_args = mock_client.models.generate_content.call_args[1]
        assert "model" in called_args
        assert called_args["model"] == "gemma-3-4b-it"
        assert firstpage in called_args["contents"]

def test_create_meta_data_connection_error():
    """Test dat een verbinding/fout met het model correct wordt afgehandeld."""
    firstpage = "Titel van het document\nIntroductie tekst..."

    with patch("app.application.gemini_llm.gemini_client") as mock_client:
        mock_client.models.generate_content.side_effect = ConnectionError("Model niet beschikbaar")

        with pytest.raises(ConnectionError, match="Model niet beschikbaar"):
            create_meta_data(firstpage)