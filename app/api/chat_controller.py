# app/api/chat_controller.py
import random

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.params import Depends
from sqlalchemy.orm import Session

from app.api.dto.chat_request import ChatRequest
from app.api.dto.chat_response import ChatResponse
from app.application import llm_service
from app.application.text_analyzer import extract_game_name_from_question
from app.application.utils.recommendation import is_recommendation_question, INTRO_TEMPLATES, fetch_recommendations
from app.infrastructure.auth.verify_api_key import verify_api_key

from app.infrastructure.database.sqlalchemy_repository import (
    get_db,
    insert_knowledge_chunk,
    get_cached_answer,
    store_cached_answer
)
from app.application.document_processing_service import process_pdf_for_rag
from app.application.rag_service import rag_query
from app.application.ollama_embedding import embed_text
from fastapi.responses import StreamingResponse
from typing import Generator

from app.application.text_analyzer import normalize_question
from app.application.utils.streaming import stream_cached_answer, stream_text

router = APIRouter(prefix="",
                   tags=["Chatbot"],
                   dependencies=[Depends(verify_api_key)]
                   )


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db), authenticated_team: str = Depends(verify_api_key)):
    print(f"[AUTH] Request van {authenticated_team}")
    try:
        print(f"[FLOW] /chat gestart | team={req.team_number}")

        if is_recommendation_question(req.question):
            print("[FLOW] Recommendation intent gedetecteerd")

            user_id = str(req.user_id).strip().replace(":", "")
            print(f"[DATA] user_id={user_id}")

            recommendations = fetch_recommendations(user_id)
            print(f"[RESULT] {len(recommendations)} recommendations ontvangen")

            intro = random.choice(INTRO_TEMPLATES)
            game_list = "\n".join(f"- {game}" for game in recommendations)

            return ChatResponse(
                answer=f"{intro}\n\n{game_list}",
                sources=[]
            )

        # Game detectie
        identified_game_name = extract_game_name_from_question(req.question)
        final_game = identified_game_name if identified_game_name else req.game_name

        print(f"[DATA] game_filter={final_game or 'geen'}")

        normalized_question = normalize_question(req.question)
        question_embedding = embed_text(normalized_question)

        # Controleer cache
        cached = get_cached_answer(db, question_embedding, final_game, req.team_number)
        if cached:
            print(f"[CACHE] HIT (similarity={cached['similarity']:.2f})")
            return ChatResponse(
                answer=cached["answer"],
                sources=cached["sources"]
            )

        print("[CACHE] MISS → RAG gestart")

        rag_result = rag_query(req.question, final_game, req.team_number)
        context_text = rag_result["context_text"]
        sources = rag_result["sources"]

        if not context_text.strip():
            print("[RAG] Geen context gevonden")
            return ChatResponse(
                answer="Ik kon geen relevante informatie vinden.",
                sources=[]
            )

        print("[RAG] Context gevonden → LLM antwoord genereren")

        # In chat functie:
        generated_answer = llm_service.get_answer(req.model_provider, req.question, context_text)

        store_cached_answer(
            db,
            normalized_question,
            req.question,
            final_game,
            req.team_number,
            generated_answer,
            sources,
            question_embedding
        )

        print("[FLOW] Antwoord gegenereerd en gecached")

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


@router.post("/upload-document")
async def upload_document(
        file: UploadFile = File(...),
        provider: str = Form("ollama"),
        db: Session = Depends(get_db), authenticated_team: str = Depends(verify_api_key)
):
    print(f"[AUTH] Request van {authenticated_team}")
    # Valideer bestandstype zo vroeg mogelijk
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Alleen PDF-bestanden toegestaan."
        )

    filename = file.filename
    print(f"[FLOW] Upload gestart | file={filename}")

    try:
        # Lees volledige PDF in geheugen
        file_content = await file.read()
        print(f"[DATA] Bestand ingelezen ({len(file_content)} bytes)")

        # Extraheer tekst en split in RAG-chunks
        chunks_to_process = process_pdf_for_rag(file_content, filename, provider)

        if not chunks_to_process:
            print("[ERROR] Geen tekst kunnen extraheren uit PDF")
            raise HTTPException(
                status_code=422,
                detail="Kon geen tekst extraheren uit PDF."
            )

        print(f"[FLOW] {len(chunks_to_process)} chunks gegenereerd → embedding gestart")

        # Embed en sla elke chunk op
        total_stored = 0

        for chunk_data in chunks_to_process:
            formated_chunk = f"Metadata: {chunk_data['meta_data']}\nContent: {chunk_data['content']}"

            # Genereer de embedding vector
            vector_list = embed_text(formated_chunk)

            # Sla de data op in de database via de abstracte functie
            insert_knowledge_chunk(db, chunk_data, vector_list)
            total_stored += 1

        db.commit()
        print(f"[DB] chunks succesvol opgeslagen")

        return {
            "message": "PDF verwerkt en chunks opgeslagen.",
            "filename": filename,
            "total_chunks": len(chunks_to_process)
        }

    except HTTPException:
        # laat HTTPExceptions ongemoeid zodat FastAPI de juiste statuscode gebruikt
        raise

    except Exception as e:
        # Rollback voorkomt half opgeslagen documenten
        db.rollback()
        print(f"[ERROR] Documentverwerking mislukt | file={filename} | {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/stream")
def chat_stream(req: ChatRequest, db: Session = Depends(get_db), authenticated_team: str = Depends(verify_api_key)):
    print(f"[AUTH] Request van {authenticated_team}")
    try:
        print(f"[FLOW] /chat/stream gestart | team={req.team_number}")

        if is_recommendation_question(req.question):
            print("[FLOW] Recommendation intent (stream)")

            if not req.user_id or not req.user_id.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Om aanbevelingen te kunnen geven, moet een geldig 'user_id' worden meegegeven."
                )

            user_id = str(req.user_id).strip().replace(":", "")
            print(f"[DATA] user_id={user_id}")

            recommendations = fetch_recommendations(user_id)
            print(f"[RESULT] {len(recommendations)} recommendations")

            intro = random.choice(INTRO_TEMPLATES)
            game_list = "\n".join(
                f"- {g['name']}" if isinstance(g, dict) else f"- {g}"
                for g in recommendations
            )

            final_answer = f"{intro}\n\n{game_list}"

            def recommendation_stream():
                print("[STREAM] Recommendation stream gestart")
                yield from stream_text(final_answer)
                print("[STREAM] Recommendation stream afgerond")

            return StreamingResponse(
                recommendation_stream(),
                media_type="text/plain"
            )

        # Game detectie
        identified_game_name = extract_game_name_from_question(req.question)
        final_game = identified_game_name if identified_game_name else req.game_name
        print(f"[DATA] game_filter={final_game or 'geen'}")

        normalized_question = normalize_question(req.question)
        question_embedding = embed_text(normalized_question)

        cached = get_cached_answer(db, question_embedding, final_game, req.team_number)

        if cached:
            print("[CACHE] HIT → streaming cached antwoord")

            def cached_stream():
                yield from stream_cached_answer(cached["answer"])

            return StreamingResponse(
                cached_stream(),
                media_type="text/plain"
            )

        print("[CACHE] MISS → RAG gestart (stream)")

        rag_result = rag_query(req.question, final_game, req.team_number)
        context_text = rag_result["context_text"]
        sources = rag_result["sources"]

        if not context_text.strip():
            print("[RAG] Geen context gevonden")

            def empty_stream():
                yield "Ik kon geen relevante informatie vinden."

            return StreamingResponse(empty_stream(), media_type="text/plain")

        def stream_generator() -> Generator[str, None, None]:
            print("[STREAM] LLM stream gestart")
            full_answer = ""

            stream_source = llm_service.get_streaming_answer(
                req.model_provider,
                req.question,
                context_text
            )

            for chunk in stream_source:
                full_answer += chunk
                yield chunk

            store_cached_answer(
                db,
                normalized_question,
                req.question,
                final_game,
                req.team_number,
                full_answer,
                sources,
                question_embedding
            )

            print("[STREAM] LLM stream afgerond en gecached")

        return StreamingResponse(
            stream_generator(),
            media_type="text/plain"
        )

    except Exception as e:
        print(f"[FOUT] Streaming chat mislukt: {e}")
        raise HTTPException(status_code=500, detail="Streaming mislukt")
