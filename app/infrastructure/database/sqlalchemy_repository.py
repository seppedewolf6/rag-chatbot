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


def get_context(team_number: int, game_name: str | None = None):
    """
       Haalt relevante context op uit de database met filtering op team en optionele filtering op game naam.
       """
    # Basis SQL-query
    sql_query = "SELECT id, source, content, metadata, embedding FROM knowledge"

    # WHERE-clausules en parameters
    where_clauses = []
    params = {}

    # 1. Filtering op team nummer (case-insensitive)
    team_filter = f"team {team_number}"  # lowercase voor consistentie
    where_clauses.append("LOWER(metadata) LIKE LOWER(:team_filter)")
    params['team_filter'] = f"%{team_filter}%"

    # 2. Optionele filtering op game naam (case-insensitive)
    clean_game_name = game_name.strip().lower() if game_name else None
    if clean_game_name:
        where_clauses.append("LOWER(metadata) LIKE LOWER(:game_filter)")
        params['game_filter'] = f"%{clean_game_name}%"
    else:
        where_clauses.append("LOWER(metadata) LIKE LOWER(:general_filter)")
        params['general_filter'] = f"%general%"

    # 3. Voeg de WHERE-clausules samen
    if where_clauses:
        sql_query += " WHERE " + " AND ".join(where_clauses)

    # Logging
    print(f"[LOG] SQL-Query: {sql_query}")
    print(f"[LOG] Parameters: {params}")

    # 4. Voer de query uit
    with engine.connect() as conn:
        result = conn.execute(
            text(sql_query),
            params
        )
        rows = result.fetchall()

    return [
        {
            "id": row[0],
            "source": row[1],
            "content": row[2],
            "metadata": row[3],
            "embedding": row[4],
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
