# app/application/utils/recommendation.py
import random
import requests

RECOMMENDATION_KEYWORDS = [
    "recommend",
    "suggest",
    "which game",
    "what should i play",
    "game should i play",
    "games should i play"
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
    Probeer eerst de externe Recommendation Service,
    bij failure fallback naar localhost (Docker setup).
    """
    urls_to_try = [
        f"https://recommendation.team3.techtitans.be/recommendation-system/{user_id}/recommendations",
        f"http://host.docker.internal:8800/recommendations/{user_id}"
    ]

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
        {"name": "User doesn't have recommendations."},
        {"name": "Try running the recommendation service locally if not deployed to try again."},
        {"name": "Otherwise contact the AI-team :)"}
    ]