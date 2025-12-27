# app/infrastructure/database/sqlalchemy_repository.py
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from typing import Generator, Dict, List
import os
import json
from app.application.utils.math import cosine_similarity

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


def get_cached_answer(
    db: Session,
    question_embedding: list[float],
    game_name: str,
    team_number: int,
    similarity_threshold: float = 0.7
):
    # Haal alle mogelijke cache entries
    sql = text("""
        SELECT original_question, answer, sources, embedding
        FROM chat_cache
        WHERE game_name = :game AND team_number = :team
    """)

    rows = db.execute(sql, {"game": game_name, "team": team_number}).fetchall()

    best_match = None
    highest_similarity = 0.0

    for row in rows:
        cached_embedding = row[3]
        sim = cosine_similarity(question_embedding, cached_embedding)
        print(
            f"[CACHE DEBUG] "
            f"similarity={sim:.3f} | "
            f"cached='{row[0]}'"
        )

        if sim > highest_similarity:
            highest_similarity = sim
            best_match = row

    if best_match and highest_similarity >= similarity_threshold:
        return {
            "original_question": best_match[0],
            "answer": best_match[1],
            "sources": best_match[2],
            "similarity": highest_similarity
        }

    return None


def store_cached_answer(
        db: Session,
        normalized_question: str,
        original_question: str,
        game_name: str,
        team_number: int,
        answer: str,
        sources,
        embedding: list[float]
):
    sql = text("""
               INSERT INTO chat_cache (normalized_question,
                                       original_question,
                                       game_name,
                                       team_number,
                                       answer,
                                       sources,
                                       embedding)
               VALUES (:question,
                       :original,
                       :game,
                       :team,
                       :answer,
                       :sources,
                       :embedding)

               ON CONFLICT (normalized_question, game_name, team_number)
                   DO UPDATE SET answer  = EXCLUDED.answer,
                                 sources = EXCLUDED.sources
               """)

    db.execute(sql, {
        "question": normalized_question,
        "original": original_question,
        "game": game_name,
        "team": team_number,
        "answer": answer,
        "sources": json.dumps(sources),
        "embedding": embedding
    })

    db.commit()
