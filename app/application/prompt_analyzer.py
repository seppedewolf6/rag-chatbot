from app.domain.game_names import GameName


def extract_game_name_from_question(question: str) -> str | None:
    q_lower = question.lower()

    # Gebruik de vaste lijst van sleutelwoorden uit de Enum
    for game_keyword in GameName.get_all_keywords():
        if game_keyword in q_lower:
            # retourneerd de gevonden sleutelwoord (bv. "chess")
            return game_keyword

    return None