from app.application.ollama_llm import answer_ollama, answer_stream_ollama, create_meta_data_ollama
from app.application.gemini_llm import answer_gemini, answer_stream_gemini, create_meta_data_gemini


def get_answer(provider: str, question: str, context: str):
    if provider == "gemini":
        print("[LOG] Using gemini for generation")
        return answer_gemini(question, context)
    print("[LOG] Using ollama for generation")
    return answer_ollama(question, context)

def get_streaming_answer(provider: str, question: str, context: str):
    if provider == "gemini":
        print("[LOG] Using gemini for generation")
        return answer_stream_gemini(question, context)
    print("[LOG] Using ollama for generation")
    return answer_stream_ollama(question, context)

def get_metadata(provider: str, context: str):
    if provider == "gemini":
        print("[LOG] Using gemini for metadata generation")
        return create_meta_data_gemini(context)
    print("[LOG] Using ollama for metadata generation")
    return create_meta_data_ollama(context)