import io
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

@pytest.fixture
def mock_chunks():
    # Mock van de chunks die uit een PDF gehaald zouden worden
    return [
        {"text_to_embed": "Dit is een stukje tekst uit de PDF."},
        {"text_to_embed": "Nog een stukje tekst."}
    ]


@pytest.fixture
def mock_process_pdf_for_rag(mock_chunks):
    with patch("app.api.chat_controller.process_pdf_for_rag") as p:
        p.return_value = mock_chunks
        yield p


@pytest.fixture
def mock_embed_text():
    with patch("app.api.chat_controller.embed_text") as p:
        p.return_value = [0.1, 0.2, 0.3]  # Dummy embedding
        yield p


@pytest.fixture
def mock_insert_knowledge_chunk():
    with patch("app.api.chat_controller.insert_knowledge_chunk") as p:
        yield p

@pytest.fixture
def mock_process_pdf_for_rag():
    # Patch de functie op de plek waar hij geïmporteerd wordt in chat_controller
    with patch("app.api.chat_controller.process_pdf_for_rag") as mock_func:
        yield mock_func

""" ========== TESTS VOOR /chat ENDPOINT ========== """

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

""" ========== TESTS VOOR /upload-document ENDPOINT ========== """

def test_upload_document_happy_path(
    mock_process_pdf_for_rag,
    mock_embed_text,
    mock_insert_knowledge_chunk
):
    # Maak een fake PDF-bestand
    file_content = b"%PDF-1.4 fake content"
    files = {"file": ("test.pdf", io.BytesIO(file_content), "application/pdf")}

    response = client.post("/upload-document", files=files)

    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "test.pdf"
    assert data["total_chunks"] == 2
    assert "PDF verwerkt en chunks opgeslagen." in data["message"]

    mock_process_pdf_for_rag.assert_called_once()
    assert mock_embed_text.call_count == 2
    assert mock_insert_knowledge_chunk.call_count == 2


def test_upload_document_non_pdf_file():
    files = {"file": ("test.txt", io.BytesIO(b"Hello"), "text/plain")}

    response = client.post("/upload-document", files=files)
    assert response.status_code == 400
    data = response.json()
    assert data["detail"] == "Alleen PDF-bestanden toegestaan."


def test_upload_document_no_text_extracted(mock_process_pdf_for_rag):
    # Simuleer dat PDF parsing geen tekst oplevert
    mock_process_pdf_for_rag.return_value = []

    file_content = b"%PDF-1.4 fake content"
    files = {"file": ("test.pdf", io.BytesIO(file_content), "application/pdf")}

    response = client.post("/upload-document", files=files)
    assert response.status_code == 422
    data = response.json()
    assert data["detail"] == "Kon geen tekst extraheren uit PDF."


def test_upload_document_exception_rolled_back(
    mock_process_pdf_for_rag,
    mock_embed_text,
    mock_insert_knowledge_chunk
):
    # Simuleer een fout tijdens insert
    mock_insert_knowledge_chunk.side_effect = Exception("DB fout")

    file_content = b"%PDF-1.4 fake content"
    files = {"file": ("test.pdf", io.BytesIO(file_content), "application/pdf")}

    response = client.post("/upload-document", files=files)
    assert response.status_code == 500
    data = response.json()
    assert "DB fout" in data["detail"]