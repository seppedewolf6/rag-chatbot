# tests/test_document_processing_service.py

from unittest.mock import patch, MagicMock
from app.application.document_processing_service import chunk_text_langchain, process_pdf_for_rag


def test_chunk_text_langchain_valid_text():
    """Test dat een normale tekst correct wordt opgesplitst in chunks."""
    # ARRANGE
    text = "Dit is een voorbeeldtekst voor chunking. " * 50  # korte tekst, herhaald
    # ACT
    chunks = chunk_text_langchain(text)
    # ASSERT
    assert len(chunks) > 0
    for chunk in chunks:
        assert isinstance(chunk, str)
        assert len(chunk) <= 1000 + 200  # chunk_size + overlap


@patch("app.application.document_processing_service.RecursiveCharacterTextSplitter.split_text")
def test_chunk_text_langchain_mocked_error(mock_split):
    """Test chunk_text_langchain met een mock die een foutige output simuleert."""
    # ARRANGE
    text = "Onbruikbare tekst"
    mock_split.return_value = []  # simuleer dat er geen chunks worden gemaakt
    # ACT
    chunks = chunk_text_langchain(text)
    # ASSERT
    assert chunks == []

@patch("app.application.document_processing_service.extract_title_and_intro")
@patch("app.application.document_processing_service.create_meta_data")
@patch("pypdf.PdfReader")
def test_process_pdf_for_rag_valid_pdf(mock_pdf_reader, mock_create_meta, mock_extract_intro):
    """Test process_pdf_for_rag met een normale PDF en volledige tekst."""
    # ARRANGE
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Titel\nIntroductie tekst van PDF"
    mock_pdf_reader.return_value.pages = [mock_page]
    mock_extract_intro.return_value = "Titel\n\nIntroductie tekst van PDF"
    mock_create_meta.return_value = "metadata"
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


@patch("app.application.document_processing_service.extract_title_and_intro")
@patch("app.application.document_processing_service.create_meta_data")
@patch("pypdf.PdfReader")
def test_process_pdf_for_rag_empty_pdf(mock_pdf_reader, mock_create_meta, mock_extract_intro):
    """Test process_pdf_for_rag met een lege PDF, moet lege lijst teruggeven."""
    # ARRANGE
    mock_pdf_reader.return_value.pages = []
    mock_extract_intro.return_value = ""
    mock_create_meta.return_value = "metadata"
    file_content = b"%PDF-1.4 empty pdf"
    filename = "leeg.pdf"

    # ACT
    chunks = process_pdf_for_rag(file_content, filename)

    # ASSERT
    assert chunks == []
