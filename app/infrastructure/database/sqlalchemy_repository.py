# app/infrastructure/database/sqlalchemy_repository.py
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from typing import Generator, Dict, List
import os

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)


def get_db() -> Generator[Session, None, None]:
    db = Session(bind=engine)
    try:
        yield db
    finally:
        db.close()


def get_context():
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT id, source, content, embedding FROM knowledge")
        )
        rows = result.fetchall()
        return [
            {
                "id": row[0],
                "source": row[1],
                "content": row[2],
                "embedding": row[3],
            }
            for row in rows
        ]


def insert_knowledge_chunk(db: Session, chunk_data: Dict, vector_list: List[float]):
    # Sla de data op in de database
    sql = text("""
               INSERT INTO knowledge (source, content, embedding, metadata)
               VALUES (:source, :content, :embedding, :metadata)
               """)

    db.execute(sql, {
        "source": chunk_data["source_filename"],
        "content": chunk_data["content"],
        "embedding": vector_list,
        "metadata": chunk_data["meta_data"],
    })
