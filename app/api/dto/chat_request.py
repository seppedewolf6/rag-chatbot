# app/api/dto/chat_request.py
from pydantic import BaseModel

class ChatRequest(BaseModel):
    question: str
