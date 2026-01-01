# tests/test_ollama_embedding_functions.py

import pytest
from unittest.mock import patch, MagicMock
from requests.exceptions import ConnectionError
from app.application.ollama_llm import answer_ollama, create_meta_data_ollama


# -------------------------------------------------------------------------
# PATCH FIXTURES
# -------------------------------------------------------------------------

@pytest.fixture
def mock_requests_post():
    with patch("requests.post") as mock_post:
        yield mock_post


# -------------------------------------------------------------------------
# ANSWER TESTS
# -------------------------------------------------------------------------

def test_answer_success(mock_requests_post):
    """Test dat answer correct de response teruggeeft."""
    # ARRANGE
    question = "Wat zijn de regels van schaken?"
    context = "Schaken is een bordspel voor 2 spelers."

    mock_resp = MagicMock()
    mock_resp.json.return_value = {"response": "Dit zijn de regels van schaken."}
    mock_requests_post.return_value = mock_resp

    # ACT
    result = answer_ollama(question, context)

    # ASSERT
    assert result == "Dit zijn de regels van schaken."
    mock_requests_post.assert_called_once()
    called_json = mock_requests_post.call_args[1]["json"]
    assert question in called_json["prompt"]
    assert context in called_json["prompt"]


def test_answer_connection_error(mock_requests_post):
    """Test dat answer een ConnectionError doorgeeft."""
    # ARRANGE
    question = "Vraag?"
    context = "Context..."
    mock_requests_post.side_effect = ConnectionError("Server niet bereikbaar")

    # ACT & ASSERT
    with pytest.raises(ConnectionError, match="Server niet bereikbaar"):
        answer_ollama(question, context)


# -------------------------------------------------------------------------
# CREATE_META_DATA TESTS
# -------------------------------------------------------------------------

def test_create_meta_data_success(mock_requests_post):
    """Test dat create_meta_data correct de response teruggeeft."""
    # ARRANGE
    firstpage = "Titel van het document\nIntroductie tekst..."
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"response": "Titel van het document"}
    mock_requests_post.return_value = mock_resp

    # ACT
    result = create_meta_data_ollama(firstpage)

    # ASSERT
    assert result == "Titel van het document"
    mock_requests_post.assert_called_once()
    called_json = mock_requests_post.call_args[1]["json"]
    assert firstpage in called_json["prompt"]


def test_create_meta_data_connection_error(mock_requests_post):
    """Test dat create_meta_data een ConnectionError doorgeeft."""
    # ARRANGE
    firstpage = "Titel document"
    mock_requests_post.side_effect = ConnectionError("Server niet bereikbaar")

    # ACT & ASSERT
    with pytest.raises(ConnectionError, match="Server niet bereikbaar"):
        create_meta_data_ollama(firstpage)
