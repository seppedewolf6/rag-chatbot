import os
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'

import pytest
from unittest.mock import patch, MagicMock
from sqlalchemy.orm import Session
from sqlalchemy.engine import Result
from app.infrastructure.database import sqlalchemy_repository as repo

@pytest.fixture
def mock_conn_result():
    # Mock van de database rows die get_context moet teruggeven
    row1 = (1, "file1", "Content A", "meta1", [0.1, 0.2, 0.3])
    row2 = (2, "file2", "Content B", "meta2", [0.4, 0.5, 0.6])
    return [row1, row2]

@pytest.fixture
def mock_engine_connect(mock_conn_result):
    # Mock van de connect() contextmanager
    mock_conn = MagicMock()
    mock_result = MagicMock()
    mock_result.fetchall.return_value = mock_conn_result
    mock_conn.execute.return_value = mock_result

    # Contextmanager: __enter__ moet mock_conn teruggeven
    mock_context_manager = MagicMock()
    mock_context_manager.__enter__.return_value = mock_conn
    mock_context_manager.__exit__.return_value = None

    with patch("app.infrastructure.database.sqlalchemy_repository.engine.connect", return_value=mock_context_manager):
        yield mock_conn


@pytest.fixture
def mock_session():
    # Mock van een SQLAlchemy session
    return MagicMock(spec=Session)

def test_get_context_happy(mock_engine_connect):
    # Act
    result = repo.get_context(team_number=1, game_name="Tic Tac Toe")

    # Assert: controleer dat SQL execute is aangeroepen
    mock_engine_connect.execute.assert_called_once()
    # Controleer dat de output correct is geconverteerd
    assert len(result) == 2
    assert result[0]["id"] == 1
    assert result[0]["source"] == "file1"
    assert result[0]["embedding"] == [0.1, 0.2, 0.3]

def test_insert_knowledge_chunk_happy(mock_session):
    chunk_data = {
        "source_filename": "file1.pdf",
        "content": "Dit is de content",
        "meta_data": "team 1 – tic tac toe",
    }
    vector_list = [0.1, 0.2, 0.3]

    # Act
    repo.insert_knowledge_chunk(mock_session, chunk_data, vector_list)

    # Assert: controleer dat db.execute correct is aangeroepen
    mock_session.execute.assert_called_once()
    args, kwargs = mock_session.execute.call_args
    # SQL moet het juiste type hebben
    assert "INSERT INTO knowledge" in str(args[0])
    # Parameters correct
    assert kwargs["params"]["source"] == chunk_data["source_filename"]
    assert kwargs["params"]["content"] == chunk_data["content"]
    assert kwargs["params"]["embedding"] == vector_list
    assert kwargs["params"]["metadata"] == chunk_data["meta_data"]

