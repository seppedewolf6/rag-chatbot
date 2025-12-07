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
        json={"model": "mistral:7b", "prompt": prompt, "stream": True},
        timeout=300,
        stream=True
    )

    # Controleer of de aanvraag succesvol was
    resp.raise_for_status()

    full_response = ""

    # 2. Itereer over de responsstroom
    # De response is een stroom van JSON-objecten gescheiden door newlines
    for line in resp.iter_lines():
        if line:
            try:
                # Decodeer de bytes naar een string en parse de JSON
                chunk = json.loads(line.decode('utf-8'))

                # Voeg de gegenereerde tekst toe aan de volledige respons
                if 'response' in chunk:
                    full_response += chunk['response']

                # De 'done' vlag geeft aan wanneer de generatie is voltooid
                if chunk.get("done"):
                    # We kunnen hier eventueel de statistieken uit de laatste chunk loggen
                    break

            except json.JSONDecodeError:
                # Negeer lege of onjuiste JSON-regels
                continue

    return full_response

def create_meta_data(firstpage: str):
    prompt = f"""
        Here are the rules you have to follow:
        You are a smart assistant that generates metadata.
        Provide only the topic, no explanation.
        If the team number is present, include it in the answer. 
        If the document is about the platform, then you must include the word "general" in the answer.
        Example: Explenation Platform - Team 1 general
        Else if its about a game, include it in the answer.
        Example: Chess - Team 1 
        Strictly use the following text as context:

        {firstpage}

        Question: What is the short topic or title of this document? 
        
        """

    print(prompt)

    resp = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": "mistral:7b", "prompt": prompt, "stream": False},
        timeout=300
    )
    return resp.json()["response"]
