# app/seed_games_from_json.py
import os
import json
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.models import Game, GameRule

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://aiuser:aipassword@db:5432/aichatbot"
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# Map waar alle JSON-bestanden staan
JSON_DIR = os.path.join(os.path.dirname(__file__), "game_jsons")

def load_games_from_json():
    games = []
    for filename in os.listdir(JSON_DIR):
        if filename.endswith(".json"):
            path = os.path.join(JSON_DIR, filename)
            with open(path, "r", encoding="utf-8") as f:
                game_data = json.load(f)
                games.append(game_data)
    return games

def flatten_rules(game_json):
    """
    Zet de hiërarchische JSON om naar een lijst strings die per stap kunnen worden opgeslagen.
    Combineert alle secties inclusief uitzonderingen en voorbeelden.
    """
    rules = []
    for section, content in game_json.items():
        if isinstance(content, dict):
            for subsec, subcontent in content.items():
                rules.append(f"{section} - {subsec}: {subcontent}")
        else:
            rules.append(f"{section}: {content}")
    return rules

def seed_games():
    session = SessionLocal()
    try:
        games = load_games_from_json()
        for g in games:
            if "name" not in g:
                print("JSON bestand mist 'name' attribuut. Skipping.")
                continue

            existing = session.query(Game).filter(Game.name == g["name"]).first()
            if existing:
                print(f"Game '{g['name']}' already exists. Skipping.")
                continue

            game = Game(name=g["name"], description=g.get("description", ""))
            session.add(game)
            session.flush()  # game.id ophalen

            rules = flatten_rules(g.get("rules", {}))
            for i, rule in enumerate(rules, start=1):
                session.add(GameRule(game_id=game.id, rule_text=rule, step_number=i))

            session.commit()
            print(f"Added game '{g['name']}' with {len(rules)} rules.")
    finally:
        session.close()

if __name__ == "__main__":
    seed_games()
