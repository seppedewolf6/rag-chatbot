# app/document_processing/document_processing_service.py
from typing import List, Dict
import pypdf
import io
import re

CHUNK_SIZE = 1000
OVERLAP_SENTENCE_COUNT = 3


def chunk_text(text: str) -> List[str]:
    sentences = re.split(r'(?<=[.!?])\s+', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    chunks = []
    current_chunk = ""
    current_sentences_in_chunk = []

    for sentence in sentences:
        sentence_with_space = sentence + " "

        if len(current_chunk) + len(sentence_with_space) < CHUNK_SIZE:
            current_chunk += sentence_with_space
            current_sentences_in_chunk.append(sentence)
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())

            overlap_sentences = current_sentences_in_chunk[-OVERLAP_SENTENCE_COUNT:]

            current_chunk = " ".join(overlap_sentences)

            if len(current_chunk) + len(sentence_with_space) >= CHUNK_SIZE:
                current_chunk = sentence_with_space
                current_sentences_in_chunk = [sentence]
            else:
                current_chunk += " " + sentence
                current_sentences_in_chunk = overlap_sentences + [sentence]

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def process_pdf_for_rag(file_content: bytes, filename: str) -> List[Dict]:
    pdf_file = io.BytesIO(file_content)
    reader = pypdf.PdfReader(pdf_file)

    full_text = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text += f"\n\n{text}"

    full_text = re.sub(r"\s+", " ", full_text).strip()

    if not full_text:
        return []

    text_chunks = chunk_text(full_text)

    structured = []
    for i, chunk in enumerate(text_chunks):
        text_to_embed = f"search_document: DOCUMENT {filename} RULES: {chunk}"
        structured.append({
            "source_filename": filename,
            "chunk_index": i + 1,
            "content": chunk,
            "text_to_embed": text_to_embed
        })

    return structured
