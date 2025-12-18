# app/application/text_analyzer.py

from app.domain.game_names import GameName
import re

def extract_game_name_from_question(question: str) -> str | None:
    q_lower = question.lower()

    # Gebruik de vaste lijst van sleutelwoorden uit de Enum
    for game_keyword in GameName.get_all_keywords():
        if game_keyword in q_lower:
            # retourneerd de gevonden sleutelwoord (bv. "chess")
            return game_keyword

    return None

def extract_title_and_intro(first_page_text: str, max_chars: int = 300) -> str:

    lines = [l.strip() for l in first_page_text.split("\n") if l.strip()]

    print(f"[TEST] first lines: {lines}")

    if not lines:
        return ""

    title = lines[0]

    print(f"[TEST] title: {title}")

    first_line = lines[1]

    print(f"[TEST] first_line: {first_line}")

    intro_lines = []
    char_count = len(title)

    for line in lines[1:]:
        # Stop bij vermoedelijke nieuwe sectietitels
        if (
            line.isupper()
            or re.match(r"^\d+(\.\d+)*\s", line)  # 1. / 1.1 / 2.
            or char_count > max_chars
        ):
            break

        intro_lines.append(line)
        char_count += len(line)

    intro = " ".join(intro_lines)

    return f"{title}\n\n{intro}".strip()

def normalize_question(question: str) -> str:
    """Normaliseer een vraag voor consistente cache lookup."""
    return " ".join(question.lower().strip().split())
