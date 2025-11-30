# app/db.py
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from typing import Generator, Dict, List
import os

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency: Creeëert een nieuwe SQLAlchemy Session en zorgt ervoor
    dat deze na gebruik correct gesloten wordt (try/finally blok).
    """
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
        context = []
        for row in result.fetchall():
            context.append({
                "id": row[0],
                "source": row[1],
                "content": row[2],
                "embedding": row[3]
            })

        return context


def insert_knowledge_chunk(db: Session, chunk_data: Dict, vector_list: List[float]):

    # Sla de data op in de database
    sql_statement = text("""
                         INSERT INTO knowledge (source, content, category, embedding)
                         VALUES (:source, :content, 'uploaded_document', :embedding)
                         """)

    db.execute(sql_statement, {
        "source": chunk_data['source_filename'],
        "content": chunk_data['content'],
        "embedding": vector_list
    })
