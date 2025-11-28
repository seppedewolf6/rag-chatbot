# app/app.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.rag import rag_query
from app.model import generate_answer_gemini, generate_answer
from typing import Optional

app = FastAPI(title="Boardgame AI Chatbot")

class ChatRequest(BaseModel):
   question: str

class SourceItem(BaseModel):
   id: int
   type: str
   game_name: Optional[str] # Optional want platforminfo bevat geen game_name
   content: str

class ChatResponse(BaseModel):
   answer: str
   sources: list[SourceItem]

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
   try:
       # 2a. RAG voor spelregels
       rag_result = rag_query(req.question)
       context_text = rag_result["context_text"]
       sources = rag_result["sources"]


       if not context_text.strip():
           return ChatResponse(
               answer="Ik kon geen relevante informatie vinden.",
               sources=[]
           )

       # 3. Genereer het uiteindelijke antwoord met de opgehaalde context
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