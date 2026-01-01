# app/api/dto/chat_request.py
from pydantic import BaseModel

class ChatRequest(BaseModel):
    question: str
    team_number: int
    game_name: str | None = None
    user_id: str | None = None
    model_provider: str = "ollama"