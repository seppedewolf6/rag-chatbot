# app/application/document_processing_service.py

from typing import List, Dict
import pypdf
import io
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.application.ollama_llm import create_meta_data_ollama
from app.application.gemini_llm import create_meta_data_gemini
from app.application.text_analyzer import extract_title_and_intro

# Definiëren van een standaard chunk-grootte
CHUNK_SIZE = 1000
# Nieuwe parameter: hoeveel chars van de vorige chunk moeten overlappen in de volgende.
CHUNK_OVERLAP = 200

def chunk_text_langchain(text: str) -> List[str]:
    """
    Splitst de volledige tekst van een document op in chunks met overlap
    met behulp van de LangChain RecursiveCharacterTextSplitter.
    """
    print(f"[LOG: CHUNKER] Totale tekstlengte: {len(text)} karakters.")
    print(
        f"[LOG: CHUNKER] Chunk grootte: {CHUNK_SIZE}. Overlap: {CHUNK_OVERLAP} karakters. Gebruikt LangChain Splitter."
    )

    # 1. Initialiseer de Recursive Splitter
    # De splitter probeert eerst te splitsen op dubbele newline (alinea's),
    # dan op enkele newline, en dan op spaties. Dit behoudt de semantische structuur.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        is_separator_regex=False,
    )

    # 2. Split de tekst
    chunks = text_splitter.split_text(text)

    print(f"[LOG: CHUNKER] Chunking voltooid. Aantal chunks: {len(chunks)}.")

    return chunks


def process_pdf_for_rag(file_content: bytes, filename: str, provider="ollama") -> List[Dict]:
    """
    Leest de content van een PDF, extraheert de tekst en splitst deze in chunks.
    """
    print(f"[LOG] Start verwerking van PDF: {filename}")

    # Gebruik io.BytesIO om de binaire data als een 'file' te behandelen
    pdf_file_object = io.BytesIO(file_content)
    pdf_reader = pypdf.PdfReader(pdf_file_object)

    full_text = ""
    first_page_text = ""

    for page_num in range(len(pdf_reader.pages)):
        page = pdf_reader.pages[page_num]
        text = page.extract_text(extraction_mode="layout")
        if text:
            # Voeg de tekst toe met een scheidingsteken tussen pagina's
            full_text += f"\n\n{text}"

            if page_num == 0:
                first_page_text = text.strip()

            print(f"[LOG] Full text from pdf {full_text}")

    #Stuur enkel de titel en intro
    start_section_first_page = extract_title_and_intro(first_page_text)
    print(f"[LOG] First part of first page text from pdf {start_section_first_page}")

    # Verwijder overtollige newlines
    # Zorgt dat er maximaal \n\n overblijft.
    full_text = re.sub(r'\n\s*\n', '\n\n', full_text).strip()

    if not full_text:
        print("[WAARSCHUWING] Geen leesbare tekst gevonden in de PDF.")
        return []

    print(f"[LOG] Full text after cleaning: {full_text}")

    # Deel de volledige tekst op in chunks
    text_chunks = chunk_text_langchain(full_text)

    if provider == "ollama":
        print("[LOG] Using ollama for metadata generation")
        metadata = create_meta_data_ollama(start_section_first_page)
    else :
        print("[LOG] Using gemini for metadata generation")
        metadata = create_meta_data_gemini(start_section_first_page)

    print(f"[LOG] Metadata van LLM: {metadata}")

    # Maak de gestructureerde data
    structured_chunks = []
    for i, chunk in enumerate(text_chunks):

        text_to_embed = f"search_document: {chunk}"

        structured_chunks.append({
            "chunk_index": i + 1,
            "source_filename": filename,
            "meta_data": metadata,
            "content": chunk,  # De originele chunk
            "text_to_embed": text_to_embed  # De geprefixte tekst voor de embedding
        })


    #Logging / Debug
    print(f"[LOG] PDF verwerking voltooid. Totaal aantal structured chunks: {len(structured_chunks)}")

    print("\n" + "=" * 50)
    print("--- CHUNK VOORBEELD LOG (Top 3) ---")
    print("=" * 50)
    for i, chunk_data in enumerate(structured_chunks):
        # Toon de index, lengte, en de eerste 250 karakters van de content
        print(f"[CHUNK {chunk_data['chunk_index']}] (Lengte: {len(chunk_data['content'])} karakters)")
        print(f"Puur voor embedding:\n{chunk_data['text_to_embed'][:100]}...")
        print("--- Inhoud (eerste 250 karakters) ---")
        print(f"{chunk_data['content']}...")
        print("-" * 50)

    return structured_chunks
