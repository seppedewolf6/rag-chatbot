# app/application/utils/recommendation.py
import random
import requests
import os

RECOMMENDATION_KEYWORDS = [
    # --- Engels ---
    "recommend",
    "suggest",
    "which game",
    "what should i play",
    "what can i play",
    "good game",
    "best game",
    "fun game",
    "new game",
    "looking for a game",
    "game advice",
    "play next",

    # --- Nederlands ---
    "aanbeveling",
    "raad aan",
    "suggestie",
    "welke game",
    "wat zal ik spelen",
    "wat moet ik spelen",
    "wat kan ik spelen",
    "leuke game",
    "goede game",
    "beste game",
    "nieuwe game",
    "ik zoek een game",
    "advies over games",
    "wat raad je aan",
]


INTRO_TEMPLATES = [
    "We recommend the following games based on similar games you have played before.",
    "Based on players with similar preferences, we recommend the following games.",
    "These games are often enjoyed by players with a similar taste.",
    "Here are some games that match your playing style well.",
    "Other players like you found these games particularly interesting.",
    "Based on popular choices, we recommend these games to you.",
    "These games are likely to match your interests.",
    "We have selected a number of games that you may enjoy.",
    "These games are highly recommended based on your profile.",
    "According to our recommendations, these games are a good fit for you."
]




def is_recommendation_question(question: str) -> bool:
    q = question.lower()
    return any(keyword in q for keyword in RECOMMENDATION_KEYWORDS)


def build_recommendation_intro() -> str:
    return random.choice(INTRO_TEMPLATES)

def fetch_recommendations(user_id: str) -> list[dict]:
    """
    Probeer eerst de gedeployde Recommendation Service,
    bij failure fallback naar localhost (Docker setup).
    """

    prod_url = os.getenv("REC_SERVICE_URL_PROD")
    local_url = os.getenv("REC_SERVICE_URL_LOCAL")

    urls_to_try = []
    if prod_url:
        urls_to_try.append(f"{prod_url}/{user_id}/recommendations")
    if local_url:
        urls_to_try.append(f"{local_url}/recommendations/{user_id}")

    print(f"[LOG] available urls to try: {urls_to_try}")

    for url in urls_to_try:
        try:
            print(f"[LOG] Attempting GET {url}")
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            recommendations = response.json()
            print(f"[LOG] Recommendations fetched from {url}")
            return recommendations
        except Exception as e:
            print(f"[WARN] Could not fetch recommendations from {url}: {e}")
            continue

    # fallback mock data
    print("[WARN] Using fallback mock recommendations")
    return [
        {"name": "Something went wrong while fetching recommendations. Try running the recommendation service locally if not deployed to try again. Still not working contact the AI-Team."},

    ]