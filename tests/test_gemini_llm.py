import pytest
from unittest.mock import patch, MagicMock
from requests.exceptions import ConnectionError

import pytest
from unittest.mock import patch, MagicMock
import os

# Stap 1: Zet een dummy key zodat de import niet crasht
os.environ["GEMINI_API_KEY"] = "fake_test_key"

# Nu pas importeren
from app.application.gemini_llm import answer_gemini, create_meta_data_gemini, answer_stream_gemini

@patch("app.application.gemini_llm.gemini_client.models.generate_content")
def test_answer_gemini_success(mock_generate):
    # ARRANGE: Mock het response object van de Gemini SDK
    mock_response = MagicMock()
    mock_response.text = "De koning beweegt één stap."
    mock_generate.return_value = mock_response

    # ACT
    result = answer_gemini("Hoe beweegt de koning?", "Context regels...")

    # ASSERT
    assert result == "De koning beweegt één stap."
    mock_generate.assert_called_once()
    # Check of het juiste model wordt aangeroepen
    args, kwargs = mock_generate.call_args
    assert kwargs['model'] == "gemma-3-4b-it"

@patch("app.application.gemini_llm.gemini_client.models.generate_content")
def test_create_meta_data_gemini(mock_generate):
    # ARRANGE
    mock_response = MagicMock()
    mock_response.text = "Schaken (general)"
    mock_generate.return_value = mock_response

    # ACT
    result = create_meta_data_gemini("Dit is de eerste pagina tekst...")

    # ASSERT
    assert "general" in result
    assert result == "Schaken (general)"

@patch("app.application.gemini_llm.gemini_client.models.generate_content_stream")
def test_answer_stream_gemini(mock_generate_stream):
    # ARRANGE: Mock een iterator (stream) van responses
    chunk1 = MagicMock(); chunk1.text = "De "
    chunk2 = MagicMock(); chunk2.text = "koning."
    mock_generate_stream.return_value = [chunk1, chunk2]

    # ACT
    generator = answer_stream_gemini("Vraag", "Context")
    result_list = list(generator)

    # ASSERT
    assert result_list == ["De ", "koning."]
    assert "".join(result_list) == "De koning."