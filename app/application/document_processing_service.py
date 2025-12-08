# app/application/document_processing_service.py

from typing import List, Dict
import pypdf
import io
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.application.gemini_llm import create_meta_data

# Definiëren van een standaard chunk-grootte
CHUNK_SIZE = 1000
# Nieuwe parameter: hoeveel chars van de vorige chunk moeten overlappen in de volgende.
CHUNK_OVERLAP = 200



# def chunk_text(text: str) -> List[str]:
#
#     # Splitst de volledige tekst van een document op in chunks met overlap van zinnen
#
#     # Gebruik regex om te splitsen op sentence-ending interpunctie gevolgd door witruimte.
#     sentences = re.split(r'(?<=[.!?])\s+', text)
#     sentences = [s.strip() for s in sentences if s.strip()]  # Opschonen van lege strings
#
#     chunks = []
#     current_chunk = ""
#
#     print(f"[LOG: CHUNKER] Totale tekstlengte: {len(text)} karakters.")
#     print(
#         f"[LOG: CHUNKER] Chunk grootte: {CHUNK_SIZE}. Gebruikt semantische overlap ({OVERLAP_SENTENCE_COUNT} zinnen).")
#
#     # Houdt bij welke zinnen in de huidige chunk zitten
#     current_sentences_in_chunk = []
#
#     for sentence in sentences:
#
#         # Voeg een spatie toe voor lengteberekening, tenzij het de eerste zin is
#         sentence_with_space = sentence + " "
#
#         if len(current_chunk) + len(sentence_with_space) < CHUNK_SIZE:
#             # De zin past, voeg hem toe
#             current_chunk += sentence_with_space
#             current_sentences_in_chunk.append(sentence)
#         else:
#             # De zin past niet, sluit de huidige chunk af
#             if current_chunk:
#                 chunks.append(current_chunk.strip())
#
#             # De nieuwe chunk begint met de laatste OVERLAP_SENTENCE_COUNT zinnen
#             # van de zojuist afgesloten chunk.
#
#             # Bepaal de overlap zinnen
#             overlap_sentences = current_sentences_in_chunk[-OVERLAP_SENTENCE_COUNT:]
#
#             # Start de nieuwe chunk met de overlappende zinnen plus de zin die niet paste
#             current_chunk = " ".join(overlap_sentences)
#
#             # Zorg ervoor dat de nieuwe chunk begint met de zin die niet paste
#             # We moeten controleren of de overlap_sentences + de nieuwe zin de limiet niet overschrijden
#             if len(current_chunk) + len(sentence_with_space) >= CHUNK_SIZE:
#                 # Als zelfs de overlap + de nieuwe zin te groot is, voegen we de overlap toe als een aparte chunk
#                 # en starten we de volgende chunk puur met de nieuwe zin.
#                 current_chunk = sentence_with_space
#                 current_sentences_in_chunk = [sentence]
#             else:
#                 # Normale situatie: voeg de zin die niet paste toe aan de overlappende zinnen
#                 current_chunk += sentence_with_space
#                 current_sentences_in_chunk = overlap_sentences + [sentence]
#
#     # Vergeet de laatste chunk niet toe te voegen
#     if current_chunk.strip() and (not chunks or chunks[-1] != current_chunk.strip()):
#         chunks.append(current_chunk.strip())
#
#     print(f"[LOG: CHUNKER] Chunking voltooid. Aantal chunks: {len(chunks)}.")
#
#     return chunks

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


def process_pdf_for_rag(file_content: bytes, filename: str) -> List[Dict]:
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

    # STAP 2: Opschoning van horizontale witruimte
    # Vervang meerdere SPATIES of TABS door één spatie, maar laat de \n (newlines) MET RUST!
    #full_text = re.sub(r'[ \t]+', ' ', full_text)

    # STAP 3: Verwijder overtollige newlines
    # Zorgt dat er maximaal \n\n overblijft.
    full_text = re.sub(r'\n\s*\n', '\n\n', full_text).strip()

    if not full_text:
        print("[WAARSCHUWING] Geen leesbare tekst gevonden in de PDF.")
        return []

    print(f"[LOG] Full text after cleaning: {full_text}")

    # Deel de volledige tekst op in chunks
    text_chunks = chunk_text_langchain(full_text)

    metadata = create_meta_data(first_page_text)
    print(f"[LOG] Metadata van gemini: {metadata}")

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
