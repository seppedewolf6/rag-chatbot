from app.application.ollama_llm import answer_ollama, answer_stream_ollama
from app.application.gemini_llm import answer_gemini, answer_stream_gemini

def get_answer(provider: str, question: str, context: str):
    if provider == "gemini":
        return answer_gemini(question, context)
    return answer_ollama(question, context)

def get_streaming_answer(provider: str, question: str, context: str):
    if provider == "gemini":
        return answer_stream_gemini(question, context)
    return answer_stream_ollama(question, context)