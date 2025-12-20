import numpy as np
from typing import Generator

def stream_cached_answer(answer: str, chunk_size: int = 50) -> Generator[str, None, None]:
    """
    Splitst een volledig antwoord in vaste chunks voor StreamingResponse.
    """
    for i in range(0, len(answer), chunk_size):
        yield answer[i:i + chunk_size]


def cosine_similarity(vec1: list[float], vec2: list[float]) -> float:
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    if np.linalg.norm(v1) == 0 or np.linalg.norm(v2) == 0:
        return 0.0
    return float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2)))
