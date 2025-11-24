# app/seed_platform_info.py
import os
import json
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.models import PlatformInfo

# Database setup
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://aiuser:aipassword@localhost:6432/aichatbot"
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# Directory waar alle platform JSON-bestanden staan
PLATFORM_DIR = os.path.join(os.path.dirname(__file__), "../data/platform")


def load_platform_from_json():
    """Laad alle JSON bestanden uit de platform map en return een dict {filename: data}."""
    platform_data = {}
    for filename in os.listdir(PLATFORM_DIR):
        if filename.endswith(".json"):
            path = os.path.join(PLATFORM_DIR, filename)
            with open(path, "r", encoding="utf-8") as f:
                key = os.path.splitext(filename)[0]  # bestandsnaam zonder extensie
                platform_data[key] = json.load(f)
    return platform_data


def flatten_platform_data(data, parent_key=""):
    """Zet hiërarchische JSON om naar platte key-value paren."""
    items = []

    if isinstance(data, dict):
        for k, v in data.items():
            new_key = f"{parent_key}.{k}" if parent_key else k
            items.extend(flatten_platform_data(v, new_key))
    elif isinstance(data, list):
        value = "\n".join(map(str, data))
        items.append((parent_key, value))
    else:
        items.append((parent_key, str(data)))

    return items


def seed_platform_info():
    """Seed platform info vanuit alle JSON-bestanden naar de database, volledig blind."""
    platform_data = load_platform_from_json()

    with SessionLocal() as session:
        for file_key, data in platform_data.items():
            flat_items = flatten_platform_data(data, parent_key=file_key)
            for key, value in flat_items:
                session.add(PlatformInfo(key=key, value=value))
                print(f"Added platform key '{key}'")

        session.commit()
        print("Platform info seeding finished.")


if __name__ == "__main__":
    seed_platform_info()
