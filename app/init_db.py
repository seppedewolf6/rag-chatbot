# app/init_db.py
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.db import Base
import app.models

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg2://aiuser:aipassword@localhost:6432/aichatbot"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created.")

    # Truncate everything
    with SessionLocal() as session:
        session.execute(text("SET session_replication_role = replica;"))
        session.execute(text("TRUNCATE TABLE game_rules RESTART IDENTITY CASCADE;"))
        session.execute(text("TRUNCATE TABLE games RESTART IDENTITY CASCADE;"))
        session.execute(text("TRUNCATE TABLE platform_info RESTART IDENTITY CASCADE;"))
        session.execute(text("SET session_replication_role = DEFAULT;"))
        session.commit()
        print("All tables truncated and ready for seeding.")


if __name__ == "__main__":
    init_db()

