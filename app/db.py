# app/db.py
from sqlalchemy import create_engine, text
import os

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

def get_context():
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT id, category, content, embedding FROM knowledge")
        )
        context = []
        for row in result.fetchall():
            context.append({
                "id": row[0],
                "category": row[1],
                "content": row[2],
                "embedding": row[3]
            })

        return context
