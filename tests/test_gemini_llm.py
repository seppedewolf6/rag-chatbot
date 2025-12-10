import pytest
from unittest.mock import patch, MagicMock

# We testen de functies in deze module
import app.application.gemini_llm as gemini_llm


@pytest.fixture(scope="module")
def mock_env():
    with patch("app.application.gemini_llm.os.getenv", return_value="dummy-key"):
        yield


@pytest.fixture(scope="module")
def mock_client_constructor(mock_env):
    with patch("app.application.gemini_llm.genai.Client") as mock_client_cls:
        mock_instance = MagicMock()
        mock_client_cls.return_value = mock_instance
        yield mock_instance


@pytest.fixture()
def mock_generate_content(mock_client_constructor):
    # Prepare a default mocked LLM response
    response = MagicMock()
    response.text = "mocked default response"
    mock_client_constructor.models.generate_content.return_value = response
    return mock_client_constructor.models.generate_content


def test_generate_answer_gemini_normal(self, mock_generate_content):
    from app.application.gemini_llm import generate_answer_gemini
    mock_generate_content.return_value.text = "Antwoord tekst"

    result = generate_answer_gemini(
        question="Wat zijn de regels?",
        context="Hier staan de spelregels."
    )

    assert result == "Antwoord tekst"
    mock_generate_content.assert_called_once()

    called_args, called_kwargs = mock_generate_content.call_args
    assert "gemini-2.5-flash" in called_kwargs.get("model", "")
    assert "Wat zijn de regels?" in called_kwargs.get("contents", "")
    assert "Hier staan de spelregels." in called_kwargs.get("contents", "")


def test_generate_answer_gemini_multiline(self, mock_generate_content):
    from app.application.gemini_llm import generate_answer_gemini

    mock_generate_content.return_value.text = "Lijn 1\nLijn 2"

    result = generate_answer_gemini(
        question="Hoe werkt dit?",
        context="Uitleg volgt."
    )

    assert result == "Lijn 1\nLijn 2"
    mock_generate_content.assert_called_once()


def test_create_meta_data_basic(self, mock_generate_content):
    from app.application.gemini_llm import create_meta_data

    mock_generate_content.return_value.text = "Tic Tac Toe"

    result = create_meta_data("Document uitleg eerste pagina")

    assert result == "Tic Tac Toe"
    mock_generate_content.assert_called_once()

    args, kwargs = mock_generate_content.call_args
    assert "Wat is het korte onderwerp" in kwargs.get("contents", "")
    assert "Document uitleg" in kwargs.get("contents", "")


def test_create_meta_data_with_team(self, mock_generate_content):
    from app.application.gemini_llm import create_meta_data

    mock_generate_content.return_value.text = "Team 3 – Stratego"

    result = create_meta_data("Team 3 document over Stratego regels")

    assert result == "Team 3 – Stratego"
    mock_generate_content.assert_called_once()
