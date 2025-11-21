# app/init_db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db import Base
import os
import subprocess

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://aiuser:aipassword@db:5432/aichatbot"
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created.")

    # Roep automatisch het seeding script aan
    seed_script = os.path.join(os.path.dirname(__file__), "seed_games_from_json.py")
    print(f"Seeding games from JSON using {seed_script}...")
    subprocess.run(["python", seed_script], check=True)

if __name__ == "__main__":
    init_db()
