# app/application/ollama_llm.py

import requests
import json

OLLAMA_URL = "http://ollama:11434"


def answer(question: str, context: str) -> str:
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

def create_meta_data(firstpage: str):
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
