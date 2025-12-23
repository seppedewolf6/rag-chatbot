# app/application/utils/recommendation.py
import random

RECOMMENDATION_KEYWORDS = [
    "raad",
    "aanbevel",
    "aanraden",
    "welke spellen",
    "welke games",
    "zou ik spelen"
]

INTRO_TEMPLATES = [
    "We raden deze spellen hieronder aan omdat je eerder gelijkaardige spellen hebt gespeeld.",
    "Op basis van gelijkaardige spelers bevelen we de volgende spellen aan.",
    "Deze spellen worden vaak leuk gevonden door spelers met een gelijkaardige smaak.",
    "Hier zijn enkele spellen die goed bij jouw speelstijl passen.",
    "Andere spelers zoals jij vonden deze spellen bijzonder interessant.",
    "Op basis van populaire keuzes raden we je deze spellen aan.",
    "Deze spellen sluiten goed aan bij wat je waarschijnlijk leuk vindt.",
    "We hebben een aantal spellen geselecteerd die je mogelijk aanspreken.",
    "Deze spellen worden sterk aanbevolen binnen jouw profiel.",
    "Volgens onze aanbevelingen passen deze spellen goed bij jou."
]

def is_recommendation_question(question: str) -> bool:
    q = question.lower()
    return any(keyword in q for keyword in RECOMMENDATION_KEYWORDS)

def build_recommendation_intro() -> str:
    return random.choice(INTRO_TEMPLATES)
