from typing import Generator

def stream_cached_answer(answer: str, chunk_size: int = 50) -> Generator[str, None, None]:
    """
    Splitst een volledig antwoord in vaste chunks voor StreamingResponse.
    """
    for i in range(0, len(answer), chunk_size):
        yield answer[i:i + chunk_size]