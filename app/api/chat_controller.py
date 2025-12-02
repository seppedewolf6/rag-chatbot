# app/api/chat_controller.py
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.params import Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.infrastructure.database.sqlalchemy_repository import (
    get_db,
    insert_knowledge_chunk
)
from app.application.document_processing_service import process_pdf_for_rag
from app.application.rag_service import rag_query
from app.infrastructure.model.ollama_embedding import embed_text
from app.infrastructure.model.gemini_llm import generate_answer_gemini

router = APIRouter(prefix="", tags=["Chatbot"])


class ChatRequest(BaseModel):
    question: str


class SourceItem(BaseModel):
    id: int
    source: str
    content: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        rag_result = rag_query(req.question)
        context_text = rag_result["context_text"]
        sources = rag_result["sources"]

        if not context_text.strip():
            return ChatResponse(
                answer="Ik kon geen relevante informatie vinden.",
                sources=[]
            )

        print(f"[LOG] Prompt naar model:\nVraag: {req.question}\nContext:\n{context_text}\n---")

        answer = generate_answer_gemini(req.question, context_text)

        return ChatResponse(
            answer=answer,
            sources=sources
        )

    except (ConnectionError, ValueError) as e:
        print(f"Fout in LLM/Embedding operatie: {e}")
        raise HTTPException(
            status_code=503,
            detail="De AI-service is tijdelijk niet beschikbaar."
        )

    except Exception as e:
        print(f"Onverwachte serverfout: {e}")
        raise HTTPException(
            status_code=500,
            detail="Onverwachte interne fout."
        )


@router.post("/upload-document")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Alleen PDF-bestanden toegestaan.")

    try:
        file_content = await file.read()
        filename = file.filename

        chunks_to_process = process_pdf_for_rag(file_content, filename)

        if not chunks_to_process:
            raise HTTPException(
                status_code=422,
                detail="Kon geen tekst extraheren uit PDF."
            )

        print(f"[LOG] {len(chunks_to_process)} chunks gegenereerd. Start embedding...")

        total_stored = 0
        for chunk_data in chunks_to_process:
            vector_list = embed_text(chunk_data["text_to_embed"])
            insert_knowledge_chunk(db, chunk_data, vector_list)
            total_stored += 1

        db.commit()

        return {
            "message": "PDF verwerkt en chunks opgeslagen.",
            "filename": filename,
            "total_chunks": len(chunks_to_process)
        }

    except Exception as e:
        db.rollback()
        print(f"[FOUT] Documentverwerking mislukte: {e}")
        raise HTTPException(status_code=500, detail=str(e))
