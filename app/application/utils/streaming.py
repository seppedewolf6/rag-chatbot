# app/application/utils/streaming.py
from typing import Generator

def stream_cached_answer(answer: str, chunk_size: int = 50) -> Generator[str, None, None]:
    for i in range(0, len(answer), chunk_size):
        yield answer[i:i + chunk_size]

def stream_text(text: str):
    for line in text.split("\n"):
        yield line + "\n"
