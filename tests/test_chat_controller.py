# tests/test_chat_controller.py

import io
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["API_KEY_AI_TEAM"] = "test-key-123"
VALID_HEADERS = {"X-API-Key": "test-key-123"}

from app.main import app

client = TestClient(app)


@pytest.fixture
def common_payload():
    return {
        "question": "Hoe beweegt de koning?",
        "game_name": "chess",
        "team_number": 1,
        "user_id": "test-user-123"
    }


@pytest.fixture
def mock_rag_result():
    return {
        "context_text": "Dit zijn de spelregels van schaak.",
        "sources": [
            {"id": 1, "source": "chess.pdf", "content": "Korte uitleg schaak"}
        ]
    }


@pytest.fixture
def mock_rag_query():
    with patch("app.api.chat_controller.rag_query") as p:
        yield p


@pytest.fixture
def mock_llm_get_answer():
    with patch("app.application.llm_service.get_answer") as p:
        yield p

@pytest.fixture
def mock_process_pdf_for_rag():
    with patch("app.api.chat_controller.process_pdf_for_rag") as p:
        yield p


@pytest.fixture
def mock_insert_knowledge_chunk():
    with patch("app.api.chat_controller.insert_knowledge_chunk") as p:
        yield p


@pytest.fixture
def mock_embed_text():
    with patch("app.api.chat_controller.embed_text") as p:
        p.return_value = [0.1] * 10
        yield p


@pytest.fixture
def mock_get_cached_answer():
    with patch("app.api.chat_controller.get_cached_answer") as p:
        p.return_value = None  # default = cache miss
        yield p


@pytest.fixture
def mock_store_cached_answer():
    with patch("app.api.chat_controller.store_cached_answer") as p:
        yield p


@pytest.fixture
def mock_llm_get_streaming_answer():
    with patch("app.application.llm_service.get_streaming_answer") as p:
        yield p


@pytest.fixture
def mock_stream_cached_answer():
    with patch("app.api.chat_controller.stream_cached_answer") as p:
        yield p


@pytest.fixture
def mock_embed_text_for_stream():
    with patch("app.api.chat_controller.embed_text") as p:
        p.return_value = [0.1] * 10
        yield p


# -------------------------------------------------------------------------
# CHAT ENDPOINT TESTS
# -------------------------------------------------------------------------


def test_chat_happy_path_returns_answer_and_sources(
        mock_rag_query,
        mock_llm_get_answer,
        mock_rag_result,
        mock_embed_text,
        mock_get_cached_answer,
        mock_store_cached_answer,
        common_payload
):
    mock_rag_query.return_value = mock_rag_result
    mock_llm_get_answer.return_value = "Het schaakstuk beweegt zo."

    response = client.post("/chat", json=common_payload, headers=VALID_HEADERS)

    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Het schaakstuk beweegt zo."
    assert len(data["sources"]) == 1
    assert data["sources"][0]["source"] == "chess.pdf"

    mock_get_cached_answer.assert_called_once()
    mock_rag_query.assert_called_once()
    mock_llm_get_answer.assert_called_once()
    mock_store_cached_answer.assert_called_once()


def test_chat_returns_fallback_when_no_context_found(
        mock_rag_query,
        mock_llm_get_answer,
        mock_embed_text,
        mock_get_cached_answer,
        common_payload
):
    mock_rag_query.return_value = {
        "context_text": "",
        "sources": []
    }

    response = client.post("/chat", json=common_payload, headers=VALID_HEADERS)
    data = response.json()

    assert response.status_code == 200
    assert data["answer"] == "Ik kon geen relevante informatie vinden."
    assert data["sources"] == []

    mock_llm_get_answer.assert_not_called()


def test_chat_returns_503_on_llm_connection_error(
        mock_rag_query,
        mock_llm_get_answer,
        mock_embed_text,
        mock_get_cached_answer,
        common_payload
):
    mock_rag_query.return_value = {
        "context_text": "Context tekst",
        "sources": []
    }
    mock_llm_get_answer.side_effect = ConnectionError("LLM offline")

    response = client.post("/chat", json=common_payload, headers=VALID_HEADERS)

    assert response.status_code == 503
    assert response.json()["detail"] == "De AI-service is tijdelijk niet beschikbaar."


def test_chat_returns_500_on_unexpected_error(
        mock_rag_query,
        mock_llm_get_answer,
        mock_embed_text,
        mock_get_cached_answer,
        common_payload
):
    mock_rag_query.return_value = {
        "context_text": "Context tekst",
        "sources": []
    }
    mock_llm_get_answer.side_effect = Exception("Onbekende fout")

    response = client.post("/chat", json=common_payload, headers=VALID_HEADERS)

    assert response.status_code == 500
    assert response.json()["detail"] == "Onverwachte interne fout."


def test_chat_returns_422_on_invalid_body():
    # ARRANGE
    invalid_body = {}

    # ACT
    response = client.post("/chat", json=invalid_body, headers=VALID_HEADERS)

    # ASSERT
    assert response.status_code == 422
    assert "detail" in response.json()


# -------------------------------------------------------------------------
# UPLOAD DOCUMENT ENDPOINT TESTS
# -------------------------------------------------------------------------


def test_upload_document_happy_path(
        mock_process_pdf_for_rag, mock_embed_text, mock_insert_knowledge_chunk
):
    # ARRANGE
    mock_process_pdf_for_rag.return_value = [
        {"meta_data": "page1", "content": "Text 1"},
        {"meta_data": "page2", "content": "Text 2"},
    ]

    file_content = b"%PDF-1.4 fake content"
    files = {"file": ("test.pdf", io.BytesIO(file_content), "application/pdf")}

    # ACT
    response = client.post("/upload-document", files=files, headers=VALID_HEADERS)

    # ASSERT
    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "test.pdf"
    assert data["total_chunks"] == 2
    assert "PDF verwerkt en chunks opgeslagen." in data["message"]
    assert mock_process_pdf_for_rag.call_count == 1
    assert mock_embed_text.call_count == 2
    assert mock_insert_knowledge_chunk.call_count == 2


def test_upload_document_rejects_non_pdf():
    # ARRANGE
    files = {"file": ("not.pdf.txt", io.BytesIO(b"hello"), "text/plain")}

    # ACT
    response = client.post("/upload-document", files=files, headers=VALID_HEADERS)

    # ASSERT
    assert response.status_code == 400
    assert response.json()["detail"] == "Alleen PDF-bestanden toegestaan."


def test_upload_document_no_text_extracted(mock_process_pdf_for_rag):
    # ARRANGE
    mock_process_pdf_for_rag.return_value = []

    file_content = b"%PDF-1.4 fake content"
    files = {"file": ("test.pdf", io.BytesIO(file_content), "application/pdf")}

    # ACT
    response = client.post("/upload-document", files=files, headers=VALID_HEADERS)

    # ASSERT
    assert response.status_code == 422
    assert response.json()["detail"] == "Kon geen tekst extraheren uit PDF."


def test_upload_document_db_insert_exception(
        mock_process_pdf_for_rag, mock_insert_knowledge_chunk, mock_embed_text
):
    # ARRANGE
    mock_process_pdf_for_rag.return_value = [
        {"meta_data": "page", "content": "testcontent"}
    ]
    mock_insert_knowledge_chunk.side_effect = Exception("DB fout")

    file_content = b"%PDF-1.4 fake content"
    files = {"file": ("test.pdf", io.BytesIO(file_content), "application/pdf")}

    # ACT
    response = client.post("/upload-document", files=files, headers=VALID_HEADERS)

    # ASSERT
    assert response.status_code == 500
    assert "DB fout" in response.json()["detail"]


# -------------------------------------------------------------------------
# STREAMING ENDPOINT TESTS
# -------------------------------------------------------------------------

def test_chat_stream_cache_hit(
        mock_get_cached_answer,
        mock_stream_cached_answer,
        mock_embed_text_for_stream,
        common_payload
):
    # ARRANGE
    cached_answer = {
        "answer": "Dit is een cached antwoord",
        "original_question": "Hoe beweegt de koning?",
        "similarity": 0.95,
        "sources": [{"id": 1, "source": "chess.pdf", "content": "Korte uitleg schaak"}]
    }
    mock_get_cached_answer.return_value = cached_answer
    mock_stream_cached_answer.return_value = iter([cached_answer["answer"]])

    # ACT
    response = client.post("/chat/stream", json=common_payload, headers=VALID_HEADERS)
    streamed_text = b"".join(response.iter_bytes()).decode()

    # ASSERT
    assert response.status_code == 200
    assert "cached antwoord" in streamed_text
    mock_get_cached_answer.assert_called_once()
    mock_stream_cached_answer.assert_called_once_with(cached_answer["answer"])


def test_chat_stream_cache_miss_returns_streamed_answer(
        mock_get_cached_answer,
        mock_rag_query,
        mock_llm_get_streaming_answer,
        mock_store_cached_answer,
        mock_embed_text_for_stream,
        common_payload
):
    # ARRANGE
    mock_get_cached_answer.return_value = None  # cache miss
    mock_rag_query.return_value = {
        "context_text": "Dit zijn de spelregels van schaak.",
        "sources": [{"id": 1, "source": "chess.pdf", "content": "Korte uitleg schaak"}]
    }
    mock_llm_get_streaming_answer.return_value = iter(["Chunk1 ", "Chunk2 "])

    # ACT
    response = client.post("/chat/stream", json=common_payload, headers=VALID_HEADERS)
    streamed_text = b"".join(response.iter_bytes()).decode()

    # ASSERT
    assert response.status_code == 200
    assert "Chunk1" in streamed_text and "Chunk2" in streamed_text
    mock_get_cached_answer.assert_called_once()
    mock_rag_query.assert_called_once()
    mock_llm_get_streaming_answer.assert_called_once_with(
        "ollama",
        common_payload["question"],
        "Dit zijn de spelregels van schaak."
    )
    mock_store_cached_answer.assert_called_once()


def test_chat_stream_no_context_found_returns_fallback(
        mock_get_cached_answer,
        mock_rag_query,
        mock_embed_text_for_stream,
        common_payload
):
    # ARRANGE
    mock_get_cached_answer.return_value = None
    mock_rag_query.return_value = {"context_text": "", "sources": []}

    # ACT
    response = client.post("/chat/stream", json=common_payload, headers=VALID_HEADERS)
    streamed_text = b"".join(response.iter_bytes()).decode()

    # ASSERT
    assert response.status_code == 200
    assert "Ik kon geen relevante informatie vinden." in streamed_text
    mock_rag_query.assert_called_once()


def test_chat_stream_raises_500_on_unexpected_error(
        mock_get_cached_answer,
        mock_rag_query,
        mock_llm_get_streaming_answer,
        common_payload
):
    # ARRANGE
    mock_get_cached_answer.return_value = None
    mock_rag_query.return_value = {
        "context_text": "Context tekst",
        "sources": []
    }
    mock_llm_get_streaming_answer.side_effect = Exception("Onbekende fout")

    # ACT
    response = client.post("/chat/stream", json=common_payload, headers=VALID_HEADERS)

    # ASSERT
    assert response.status_code == 500
    assert response.json()["detail"] == "Streaming mislukt"
