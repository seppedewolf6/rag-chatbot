# app/application/utils/recommendation.py
import random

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
