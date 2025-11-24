# app/seed_games_from_json.py
import os
import json
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.models import Game, GameRule

# Gebruik DATABASE_URL uit environment of fallback
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://aiuser:aipassword@localhost:6432/aichatbot"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# Directory waar alle game JSON-bestanden staan
JSON_DIR = os.path.join(os.path.dirname(__file__), "../data/games")


def load_games_from_json():
    """Laad alle JSON bestanden uit de games map en return een lijst van dicts."""
    games = []
    for filename in os.listdir(JSON_DIR):
        if filename.endswith(".json"):
            path = os.path.join(JSON_DIR, filename)
            with open(path, "r", encoding="utf-8") as f:
                games.append(json.load(f))
    return games


def flatten_rules(game_json):
    """
    Zet hiërarchische regels (dicts/lijsten) om naar een platte lijst van strings.
    Regels worden opgeslagen zoals ze in JSON staan.
    """
    rules = []

    if isinstance(game_json, dict):
        for section, content in game_json.items():
            if isinstance(content, dict):
                for subsec, subcontent in content.items():
                    rules.append(f"{section} - {subsec}: {subcontent}")
            else:
                rules.append(f"{section}: {content}")

    elif isinstance(game_json, list):
        for item in game_json:
            rules.append(str(item))

    else:
        rules.append(str(game_json))

    return rules


def seed_games():
    """Seed games en regels vanuit JSON naar de database zonder checks of updates."""
    games = load_games_from_json()

    with SessionLocal() as session:  # Sessie automatisch openen/sluiten
        for g in games:
            if "name" not in g:
                print("JSON bestand mist 'name' attribuut. Skipping.")
                continue

            # Voeg game toe
            game = Game(name=g["name"], description=g.get("description", ""))
            session.add(game)
            session.flush()  # game.id ophalen
            print(f"Added new game '{g['name']}'")

            # Voeg regels toe
            rules_from_json = flatten_rules(g.get("rules", {}))
            for i, rule_text in enumerate(rules_from_json, start=1):
                session.add(GameRule(game_id=game.id, rule_text=rule_text, step_number=i))
                print(f"Added rule {i} for game '{game.name}'")

        # Commit alle wijzigingen
        session.commit()
        print("Seeding finished.")


if __name__ == "__main__":
    seed_games()
