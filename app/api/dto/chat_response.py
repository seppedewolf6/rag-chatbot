# app/api/dto/chatresponse.py
from pydantic import BaseModel
from typing import List

class SourceItem(BaseModel):
    id: int
    source: str
    content: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceItem]
