import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
import os

os.environ['DATABASE_URL'] = 'sqlite:///:memory:'  # Zorg voor test-DB

from app.main import app

client = TestClient(app)

# Levert een standaard RAG-resultaat zodat tests geen echte database- of PDF-opzoekingen hoeven uit te voeren.
@pytest.fixture
def mock_rag_result():
    return {
        "context_text": "Dit zijn de spelregels van schaak.",
        "sources": [
            {"id": 1, "source": "chess.pdf", "content": "Korte uitleg schaak"}
        ]
    }

# Mockt de rag_query functie. De yield zorgt ervoor dat de patch actief is tijdens de test
@pytest.fixture
def mock_rag_query():
    with patch("app.api.chat_controller.rag_query") as p:
        yield p

# Mockt de generate_answer_gemini functie, zodat er geen echte AI-call nodig is.
@pytest.fixture
def mock_generate_answer():
    with patch("app.api.chat_controller.generate_answer_gemini") as p:
        yield p # en automatisch wordt opgeruimd (teardown) nadat de test voltooid is.



def test_chat_happy_path_returns_answer_and_sources(mock_rag_result):
    payload = {"question": "Hoe beweegt de koning?"}

    with patch("app.api.chat_controller.rag_query") as mock_rag_query:
        with patch("app.api.chat_controller.generate_answer_gemini") as mock_generate_answer:

            mock_rag_query.return_value = mock_rag_result
            mock_generate_answer.return_value = "Het schaakstuk beweegt zo."

            response = client.post("/chat", json=payload)
            assert response.status_code == 200

            data = response.json()
            assert data["answer"] == "Het schaakstuk beweegt zo."
            assert len(data["sources"]) == 1
            assert data["sources"][0]["source"] == "chess.pdf"

            mock_rag_query.assert_called_once_with("Hoe beweegt de koning?")
            mock_generate_answer.assert_called_once_with(
                "Hoe beweegt de koning?",
                "Dit zijn de spelregels van schaak."
            )


def test_chat_returns_fallback_when_no_context_found(
    mock_rag_query,
    mock_generate_answer,
):
    mock_rag_query.return_value = {
        "context_text": "",
        "sources": []
    }

    payload = {"question": "Wat zijn de regels van schaak?"}
    response = client.post("/chat", json=payload)
    data = response.json()

    assert response.status_code == 200
    assert data["answer"] == "Ik kon geen relevante informatie vinden."
    assert data["sources"] == []

    mock_generate_answer.assert_not_called()
    mock_rag_query.assert_called_once_with("Wat zijn de regels van schaak?")


def test_chat_returns_503_when_llm_raises_connection_or_value_error(
    mock_rag_query,
    mock_generate_answer
):
    # Arrange
    payload = {"question": "Hoe speel je schaak?"}

    mock_rag_query.return_value = {
        "context_text": "Dit is context.",
        "sources": []
    }

    # Laat generate_answer_gemini een ConnectionError gooien
    mock_generate_answer.side_effect = ConnectionError("LLM offline")

    # Act
    response = client.post("/chat", json=payload)

    # Assert
    assert response.status_code == 503

    data = response.json()
    assert data["detail"] == "De AI-service is tijdelijk niet beschikbaar."

    mock_rag_query.assert_called_once_with("Hoe speel je schaak?")
    mock_generate_answer.assert_called_once_with(
        "Hoe speel je schaak?",
        "Dit is context."
    )



def test_chat_returns_500_on_unexpected_exception(
    mock_rag_query,
    mock_generate_answer,
):
    # Arrange
    payload = {"question": "Waarom werkt dit niet?"}

    # Laat rag_query eerst gewoon geldige data teruggeven
    mock_rag_query.return_value = {
        "context_text": "Context tekst hier.",
        "sources": []
    }

    # Laat generate_answer_gemini een onverwachte exception gooien
    mock_generate_answer.side_effect = Exception("Onbekende fout")

    # Act
    response = client.post("/chat", json=payload)
    data = response.json()

    # Assert
    assert response.status_code == 500
    assert data["detail"] == "Onverwachte interne fout."

    mock_rag_query.assert_called_once_with("Waarom werkt dit niet?")
    mock_generate_answer.assert_called_once_with(
        "Waarom werkt dit niet?",
        "Context tekst hier."
    )


def test_chat_returns_422_when_invalid_request_body():
    # Geen body meegeven
    response = client.post("/chat", json={})

    assert response.status_code == 422

    data = response.json()

    # FastAPI validatie geeft een lijst errors waarbij één entry aangeeft dat 'question' ontbreekt
    assert "detail" in data
    assert any(
        error["loc"] == ["body", "question"] and error["type"] == "missing"
        for error in data["detail"]
    )

