# app/api/chat_controller.py
import random

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.params import Depends
from sqlalchemy.orm import Session

from app.api.dto.chat_request import ChatRequest
from app.api.dto.chat_response import ChatResponse
from app.application.text_analyzer import extract_game_name_from_question
from app.application.utils.recommendation import is_recommendation_question, INTRO_TEMPLATES

from app.infrastructure.database.sqlalchemy_repository import (
    get_db,
    insert_knowledge_chunk,
    get_cached_answer,
    store_cached_answer
)
from app.application.document_processing_service import process_pdf_for_rag
from app.application.rag_service import rag_query
from app.application.ollama_embedding import embed_text
from app.application.ollama_llm import answer, answer_stream
from fastapi.responses import StreamingResponse
from typing import Generator

from app.application.ollama_llm import answer
from app.application.text_analyzer import normalize_question
from app.application.utils.streaming import stream_cached_answer, stream_text

router = APIRouter(prefix="", tags=["Chatbot"])


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    try:

        if is_recommendation_question(req.question):
            print("[LOG] Recommendation intent gedetecteerd")

            user_id = req.user_id

            print(
                f"[LOG] Zou HTTP GET sturen naar "
                f"/recommendation-system/{user_id}/recommendations"
            )

            # FUTURE IMPLEMENTATION:
            # response = requests.get(
            #     f"http://recommendation-service/recommendation-system/{user_id}/recommendations"
            # )
            # recommendations = response.json()

            # Mock data voor nu
            recommendations = [
                {"name": "Catan"},
                {"name": "Ticket to Ride"},
                {"name": "Carcassonne"}
            ]

            # 3. Antwoord opbouwen
            intro = random.choice(INTRO_TEMPLATES)

            game_list = "\n".join(
                f"- {game['name']}" for game in recommendations
            )

            final_answer = f"{intro}\n\n{game_list}"

            return ChatResponse(
                answer=final_answer,
                sources=[]
            )


        # Game naam identificeren als die aanwezig is in de prompt
        identified_game_name = extract_game_name_from_question(req.question)
        print(f"[LOG] Geïdentificeerde Game: {identified_game_name}")

        final_game_name = identified_game_name if identified_game_name else req.game_name

        print(f"[LOG] Definitieve Game Filter: {final_game_name}")

        # Vraag normalizeren
        normalized_question = normalize_question(req.question)

        question_embedding = embed_text(normalized_question)

        # Controleer cache
        cached = get_cached_answer(db, question_embedding, final_game_name, req.team_number)
        if cached:
            print(
                f"[LOG] Cache hit "
                f"(similarity={cached['similarity']:.2f})\n"
                f"[LOG] Gecachte vraag: {cached['original_question']}\n"
                f"[LOG] Nieuwe vraag:  {req.question}"
            )
            return ChatResponse(
                answer=cached["answer"],
                sources=cached["sources"]
            )

        print(f"[LOG] Cache miss voor vraag: {req.question}")

        # RAG voor spelregels
        rag_result = rag_query(req.question, final_game_name, req.team_number)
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
        generated_answer = answer(req.question, context_text)
        # Bestaande model met api call

        # Resultaat opslaan in cache
        store_cached_answer(
            db,
            normalized_question,
            req.question,
            final_game_name,
            req.team_number,
            generated_answer,
            sources,
            question_embedding
        )

        return ChatResponse(
            answer=generated_answer,
            sources=sources
        )


    except (ConnectionError, ValueError) as e:
        # Vang fouten gerelateerd aan de LLM-verbinding of parsing
        print(f"Fout in LLM/Embedding operatie: {e}")
        raise HTTPException(
            status_code=503,
            detail="De AI-service is tijdelijk niet beschikbaar."
        )


    except Exception as e:
        # Vang alle andere onverwachte fouten
        print(f"Onverwachte serverfout: {e}")
        raise HTTPException(
            status_code=500,
            detail="Onverwachte interne fout."
        )


# Nieuw endpoint om documenten te uploaden en te verwerken
@router.post("/upload-document")
async def upload_document(
        file: UploadFile = File(...),
        db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Alleen PDF-bestanden toegestaan.")

    try:
        # Lees de binaire inhoud van het geüploade bestand
        file_content = await file.read()
        filename = file.filename

        # Parse de PDF en split de tekst in chunks
        chunks_to_process = process_pdf_for_rag(file_content, filename)

        if not chunks_to_process:
            raise HTTPException(
                status_code=422,
                detail="Kon geen tekst extraheren uit PDF."
            )

        print(f"[LOG] {len(chunks_to_process)} chunks gegenereerd. Start embedding...")

        # Embedden en opslaan in de database
        total_stored = 0
        for chunk_data in chunks_to_process:
            formated_chunk = f"Metadata: {chunk_data['meta_data']}\nContent: {chunk_data['content']}"

            # Genereer de embedding vector
            vector_list = embed_text(formated_chunk)

            # Sla de data op in de database via de abstracte functie
            insert_knowledge_chunk(db, chunk_data, vector_list)
            total_stored += 1

        db.commit()

        # Retourneren van de chunks als bevestiging van verwerking
        return {
            "message": "PDF verwerkt en chunks opgeslagen.",
            "filename": filename,
            "total_chunks": len(chunks_to_process)
        }


    except HTTPException:
        # laat HTTPExceptions ongemoeid zodat FastAPI de juiste statuscode gebruikt
        raise


    except Exception as e:
        db.rollback()
        print(f"[FOUT] Documentverwerking mislukte: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/stream")
def chat_stream(req: ChatRequest, db: Session = Depends(get_db)):
    try:

        # 1. Recommendation intent check (PRIORITEIT)
        if is_recommendation_question(req.question):
            print("[LOG] Recommendation intent gedetecteerd (stream)")

            user_id = req.user_id

            print(
                f"[LOG] Zou HTTP GET sturen naar "
                f"/recommendation-system/{user_id}/recommendations"
            )

            # FUTURE IMPLEMENTATION:
            # response = requests.get(
            #     f"http://recommendation-service/recommendation-system/{user_id}/recommendations"
            # )
            # recommendations = response.json()

            # Mock recommendations
            recommendations = [
                {"name": "Catan"},
                {"name": "Ticket to Ride"},
                {"name": "Carcassonne"}
            ]

            intro = random.choice(INTRO_TEMPLATES)

            game_list = "\n".join(
                f"- {game['name']}" for game in recommendations
            )

            final_answer = f"{intro}\n\n{game_list}"

            def recommendation_stream():
                print("[LOG] Streaming recommendation antwoord gestart")
                yield from stream_text(final_answer)
                print("[LOG] Streaming recommendation antwoord afgerond")

            return StreamingResponse(
                recommendation_stream(),
                media_type="text/plain"
            )


        # Game name bepalen
        identified_game_name = extract_game_name_from_question(req.question)
        final_game_name = identified_game_name if identified_game_name else req.game_name

        # Vraag normaliseren en embedden
        normalized_question = normalize_question(req.question)
        question_embedding = embed_text(normalized_question)

        # Cache check
        cached = get_cached_answer(db, question_embedding, final_game_name, req.team_number)

        if cached:
            print(
                f"[LOG] Streaming cache hit "
                f"(similarity={cached['similarity']:.2f})\n"
                f"[LOG] Gecachte vraag: {cached['original_question']}\n"
                f"[LOG] Nieuwe vraag:  {req.question}"
            )

            def cached_stream():
                yield from stream_cached_answer(cached["answer"])

            return StreamingResponse(
                cached_stream(),
                media_type="text/plain"
            )

        print("[LOG] Streaming cache miss")

        # RAG ophalen
        rag_result = rag_query(req.question, final_game_name, req.team_number)
        context_text = rag_result["context_text"]
        sources = rag_result["sources"]

        if not context_text.strip():
            def empty_stream():
                yield "Ik kon geen relevante informatie vinden."

            return StreamingResponse(empty_stream(), media_type="text/plain")

        def stream_generator() -> Generator[str, None, None]:
            print("[LOG] Streaming antwoord gestart")

            full_answer = ""
            for chunk in answer_stream(req.question, context_text):
                full_answer += chunk
                yield chunk

            print("[LOG] Streaming antwoord afgerond")

            # Cache opslaan met embedding
            store_cached_answer(
                db,
                normalized_question,
                req.question,
                final_game_name,
                req.team_number,
                full_answer,
                sources,
                question_embedding
            )

            print("[LOG] Streaming antwoord afgerond en gecached")

        return StreamingResponse(
            stream_generator(),
            media_type="text/plain"
        )

    except Exception as e:
        print(f"[FOUT] Streaming chat mislukt: {e}")
        raise HTTPException(status_code=500, detail="Streaming mislukt")
