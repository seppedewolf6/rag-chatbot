# tests/test_document_processing_service.py

import pytest
from unittest.mock import patch, MagicMock
from app.application.document_processing_service import chunk_text_langchain, process_pdf_for_rag


# -------------------------------------------------------------------------
# PATCH FIXTURES
# -------------------------------------------------------------------------

@pytest.fixture
def mock_split_text():
    with patch("app.application.document_processing_service.RecursiveCharacterTextSplitter.split_text") as m:
        yield m


@pytest.fixture
def mock_pdf_reader():
    with patch("pypdf.PdfReader") as m:
        yield m


@pytest.fixture
def mock_create_meta_data_ollama():
    with patch("app.application.document_processing_service.create_meta_data_ollama") as m:
        yield m

@pytest.fixture
def mock_create_meta_data_gemini():
    with patch("app.application.document_processing_service.create_meta_data_gemini") as m:
        yield m

@pytest.fixture
def mock_extract_title_and_intro():
    with patch("app.application.document_processing_service.extract_title_and_intro") as m:
        yield m


# -------------------------------------------------------------------------
# CHUNK_TEXT_LANGCHAIN TESTS
# -------------------------------------------------------------------------

def test_chunk_text_langchain_valid_text():
    """Test dat een normale tekst correct wordt opgesplitst in chunks."""
    # ARRANGE
    text = "Dit is een voorbeeldtekst voor chunking. " * 50

    # ACT
    chunks = chunk_text_langchain(text)

    # ASSERT
    assert len(chunks) > 0
    for chunk in chunks:
        assert isinstance(chunk, str)
        assert len(chunk) <= 1000 + 200  # chunk_size + overlap


def test_chunk_text_langchain_mocked_error(mock_split_text):
    """Test chunk_text_langchain met een mock die een foutige output simuleert."""
    # ARRANGE
    text = "Onbruikbare tekst"
    mock_split_text.return_value = []  # geen chunks geproduceerd

    # ACT
    chunks = chunk_text_langchain(text)

    # ASSERT
    assert chunks == []


# -------------------------------------------------------------------------
# PROCESS_PDF_FOR_RAG TESTS
# -------------------------------------------------------------------------

def test_process_pdf_for_rag_valid_pdf(
        mock_pdf_reader, mock_create_meta_data_ollama, mock_extract_title_and_intro
):
    """Test process_pdf_for_rag met een normale PDF en volledige tekst."""
    # ARRANGE
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Titel\nIntroductie tekst van PDF"
    mock_pdf_reader.return_value.pages = [mock_page]
    mock_extract_title_and_intro.return_value = "Titel\n\nIntroductie tekst van PDF"
    mock_create_meta_data_ollama.return_value = "metadata"
    file_content = b"%PDF-1.4 fake pdf content"
    filename = "voorbeeld.pdf"

    # ACT
    chunks = process_pdf_for_rag(file_content, filename)

    # ASSERT
    assert len(chunks) > 0
    for chunk in chunks:
        assert chunk["source_filename"] == filename
        assert chunk["meta_data"] == "metadata"
        assert "search_document:" in chunk["text_to_embed"]


def test_process_pdf_for_rag_empty_pdf(
        mock_pdf_reader, mock_create_meta_data_ollama, mock_extract_title_and_intro
):
    """Test process_pdf_for_rag met een lege PDF, moet lege lijst teruggeven."""
    # ARRANGE
    mock_pdf_reader.return_value.pages = []
    mock_extract_title_and_intro.return_value = ""
    mock_create_meta_data_ollama.return_value = "metadata"
    file_content = b"%PDF-1.4 empty pdf"
    filename = "leeg.pdf"

    # ACT
    chunks = process_pdf_for_rag(file_content, filename)

    # ASSERT
    assert chunks == []
