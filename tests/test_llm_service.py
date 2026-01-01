import pytest
from unittest.mock import patch
from app.application import llm_service

@pytest.fixture
def mock_answer_gemini():
    with patch("app.application.llm_service.answer_gemini") as p:
        yield p

@pytest.fixture
def mock_answer_ollama():
    with patch("app.application.llm_service.answer_ollama") as p:
        yield p

@pytest.fixture
def mock_stream_gemini():
    with patch("app.application.llm_service.answer_stream_gemini") as p:
        yield p

@pytest.fixture
def mock_stream_ollama():
    with patch("app.application.llm_service.answer_stream_ollama") as p:
        yield p


def test_get_answer_gemini(mock_answer_gemini, mock_answer_ollama):
    # Arrange
    mock_answer_gemini.return_value = "Gemini antwoord"

    # Act
    result = llm_service.get_answer("gemini", "vraag", "context")

    # Assert
    assert result == "Gemini antwoord"
    mock_answer_gemini.assert_called_once()
    mock_answer_ollama.assert_not_called()


def test_get_answer_falls_back_to_ollama(mock_answer_gemini, mock_answer_ollama):
    # Arrange
    mock_answer_ollama.return_value = "Ollama antwoord"

    # Act: Test met een onbekende provider of 'ollama'
    result = llm_service.get_answer("onbekend", "vraag", "context")

    # Assert
    assert result == "Ollama antwoord"
    mock_answer_ollama.assert_called_once()
    mock_answer_gemini.assert_not_called()


def test_get_streaming_answer_logic(mock_stream_gemini, mock_stream_ollama):
    # Arrange
    mock_stream_gemini.return_value = iter(["G-chunk"])

    # Act
    res = list(llm_service.get_streaming_answer("gemini", "v", "c"))

    # Assert
    assert res == ["G-chunk"]
    mock_stream_gemini.assert_called_once()
    mock_stream_ollama.assert_not_called()