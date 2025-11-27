# app/db.py
from sqlalchemy import create_engine, text
import os

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

def get_context():
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT id, type, game_name, content, embedding FROM knowledge")
        )
        context = []
        for row in result.fetchall():
            context.append({
                "id": row[0],
                "type": row[1],
                "game_name": row[2],
                "content": row[3],
                "embedding": row[4]
            })

        return context
