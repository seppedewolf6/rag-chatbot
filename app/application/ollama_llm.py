# app/application/ollama_llm.py

import requests
import json
import os

OLLAMA_URL = os.getenv("OLLAMA_BASE_URL")


def answer_ollama(question: str, context: str) -> str:
    prompt = f"""
        You are a board game assistant.
        Use the following rules as context for your answer. Base your answer strictly on this context:

        {context}

        This is the user's question: {question}
        Answer clearly and use steps where necessary.
        """

    resp = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": "gemma3:4b", "prompt": prompt, "stream": False},
        timeout=300
    )

    return resp.json()["response"]

def create_meta_data_ollama(firstpage: str):
    prompt = f"""
        You are a smart assistant that generates metadata.
        Strictly use the following text as context:

        {firstpage}
    
        Rules:
        1. If the team number is present in the text, then include it in the answer.
        2. Read the text that was given for context, if the text contains information about a platform, then add "(general)" to the answer.
        3. Do no add "(general)" if the text that was given for content contains information about a game.
        4. Keep the answer short, do not use any introductory phrases or explanations.
        
        Now give me the title of the text that was given as context following the given rules.
        """

    print(f"[TEST] Used promped for metadata: {prompt}")

    resp = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": "gemma3:4b", "prompt": prompt, "stream": False},
        timeout=300
    )
    return resp.json()["response"]


def answer_stream_ollama(question: str, context: str):
    """
    Generator die een antwoord van Ollama streamt.
    Yieldt tekst chunks terwijl ze binnenkomen.
    """
    prompt = f"""
    You are a board game assistant.
    Use the following rules as context for your answer. Base your answer strictly on this context:

    {context}

    This is the user's question: {question}
    Answer clearly and use steps where necessary.
    """

    # Start de streaming request
    with requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": "gemma3:4b", "prompt": prompt, "stream": True},
        stream=True,
        timeout=300
    ) as resp:
        resp.raise_for_status()

        # Ollama stuurt de response in chunks (json per line)
        for line in resp.iter_lines():
            if not line:
                continue
            try:
                data = line.decode("utf-8")
                # Elke line is JSON: {"response": "...", "done": false/true}
                chunk = json.loads(data)
                text_chunk = chunk.get("response")
                if text_chunk:
                    yield text_chunk
            except Exception as e:
                print(f"[FOUT] Fout tijdens streaming van Ollama: {e}")
                continue
