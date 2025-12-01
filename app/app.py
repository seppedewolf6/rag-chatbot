# app/app.py
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.params import Depends
from sqlalchemy.orm import Session
from app.db import get_db, insert_knowledge_chunk
from app.document_processor import process_pdf_for_rag
from pydantic import BaseModel
from app.rag import rag_query
from app.model import generate_answer_gemini, embed_text

app = FastAPI(title="Boardgame AI Chatbot")


class ChatRequest(BaseModel):
    question: str


class SourceItem(BaseModel):
    id: int
    source: str
    content: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        # RAG voor spelregels
        rag_result = rag_query(req.question)
        context_text = rag_result["context_text"]
        sources = rag_result["sources"]

        if not context_text.strip():
            return ChatResponse(
                answer="Ik kon geen relevante informatie vinden.",
                sources=[]
            )

        # Genereer het uiteindelijke antwoord met de opgehaalde context
        print(f"[LOG] Prompt naar model:\nVraag: {req.question}\nContext:\n{context_text}\n---")
        # lokaal model
        # answer = generate_answer(req.question, context)
        # Bestaande model met api call
        answer = generate_answer_gemini(req.question, context_text)
        return ChatResponse(
            answer=answer,
            sources=sources
        )

    except (ConnectionError, ValueError) as e:
        # Vang fouten gerelateerd aan de LLM-verbinding of parsing
        print(f"Fout in LLM/Embedding operatie: {e}")
        raise HTTPException(status_code=503,
                            detail="De AI-service (Ollama) is momenteel niet bereikbaar of heeft een fout geretourneerd.")
    except Exception as e:
        # Vang alle andere onverwachte fouten
        print(f"Onverwachte serverfout: {e}")
        raise HTTPException(status_code=500,
                            detail="Er is een onverwachte interne fout opgetreden tijdens het verwerken van uw verzoek.")


# Nieuw endpoint om documenten te uploaden en te verwerken
@app.post("/upload-document")
async def upload_document(file: UploadFile = File(...),
                          db: Session = Depends(get_db)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Alleen PDF-bestanden zijn toegestaan.")

    try:
        # Lees de binaire inhoud van het geüploade bestand
        file_content = await file.read()
        filename = file.filename

        # Parse de PDF en split de tekst in chunks
        chunks_to_process = process_pdf_for_rag(file_content, filename)

        if not chunks_to_process:
            raise HTTPException(status_code=422, detail="Kon geen leesbare tekst uit het PDF-bestand extraheren.")
        print(f"[LOG] Verwerking succesvol. {len(chunks_to_process)} chunks gegenereerd. Start Embedding & Opslag...")

        # Embedden en opslaan in de database
        total_stored = 0
        for chunk_data in chunks_to_process:
            text_to_embed = chunk_data['text_to_embed']

            # Genereer de embedding vector
            vector_list = embed_text(text_to_embed)

            # Sla de data op in de database via de abstracte functie
            insert_knowledge_chunk(db, chunk_data, vector_list)

            total_stored += 1

        db.commit()
        print(f"[LOG] Alle {total_stored} chunks succesvol geëmbed en opgeslagen in de database.")

        # Retourneren van de chunks als bevestiging van verwerking
        return {
            "message": "Bestand succesvol verwerkt en klaar om geëmbed en opgeslagen te worden.",
            "filename": filename,
            "total_chunks": len(chunks_to_process)
        }


    except Exception as e:
        db.rollback()
        print(f"[FOUT] Fout bij document upload en verwerking: {e}")
        raise HTTPException(status_code=500, detail=f"Interne fout tijdens verwerking: {str(e)}")