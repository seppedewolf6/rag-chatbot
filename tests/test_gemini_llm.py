import pytest
from unittest.mock import patch, MagicMock
from app.application.gemini_llm import answer_gemini, create_meta_data_gemini, answer_stream_gemini

@pytest.fixture
def mock_gemini_client():
    """Fixture die de helper patcht en een configureerbare mock client teruggeeft."""
    with patch("app.application.gemini_llm.get_gemini_client") as mock_get:
        mock_client = MagicMock()
        mock_get.return_value = mock_client
        yield mock_client

def test_answer_gemini_success(mock_gemini_client):
    # ARRANGE
    mock_response = MagicMock()
    mock_response.text = "De koning beweegt één stap."
    mock_gemini_client.models.generate_content.return_value = mock_response

    # ACT
    result = answer_gemini("Vraag", "Context")

    # ASSERT
    assert result == "De koning beweegt één stap."
    mock_gemini_client.models.generate_content.assert_called_once()

def test_create_meta_data_gemini(mock_gemini_client):
    # ARRANGE
    mock_response = MagicMock()
    mock_response.text = "Schaken (general)"
    mock_gemini_client.models.generate_content.return_value = mock_response

    # ACT
    result = create_meta_data_gemini("Tekst...")

    # ASSERT
    assert result == "Schaken (general)"

def test_answer_stream_gemini(mock_gemini_client):
    # ARRANGE
    chunk1 = MagicMock(); chunk1.text = "De "
    chunk2 = MagicMock(); chunk2.text = "koning."
    mock_gemini_client.models.generate_content_stream.return_value = [chunk1, chunk2]

    # ACT
    result = list(answer_stream_gemini("Vraag", "Context"))

    # ASSERT
    assert result == ["De ", "koning."]