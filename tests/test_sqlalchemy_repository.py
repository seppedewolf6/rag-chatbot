import os
import pytest
from unittest.mock import patch, MagicMock

# Zet DATABASE_URL voor de import
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app.infrastructure.database import sqlalchemy_repository as repo


def test_get_context_with_team_and_game():
    mock_conn = MagicMock()
    mock_result = MagicMock()
    mock_result.fetchall.return_value = [
        (1, "source1", "content1", "metadata1", [0.1, 0.2])
    ]
    mock_conn.execute.return_value = mock_result

    mock_engine_connect = MagicMock()
    mock_engine_connect.__enter__.return_value = mock_conn
    mock_engine_connect.__exit__.return_value = None

    with patch.object(repo.engine, "connect", return_value=mock_engine_connect):
        result = repo.get_context(team_number=5, game_name="TestGame")

    # Pak parameters correct uit args
    args, kwargs = mock_conn.execute.call_args
    executed_sql = str(args[0])
    params = args[1]

    assert "WHERE" in executed_sql
    assert "LOWER(metadata) LIKE LOWER(:team_filter)" in executed_sql
    assert "LOWER(metadata) LIKE LOWER(:game_filter)" in executed_sql
    assert params["team_filter"] == "%team 5%"
    assert params["game_filter"] == "%testgame%"

    assert result == [
        {
            "id": 1,
            "source": "source1",
            "content": "content1",
            "metadata": "metadata1",
            "embedding": [0.1, 0.2],
        }
    ]


def test_get_context_with_team_only():
    # Mock voor connect() als context manager
    mock_conn = MagicMock()
    mock_result = MagicMock()
    mock_result.fetchall.return_value = [
        (2, "source2", "content2", "metadata2", [0.3, 0.4])
    ]
    mock_conn.execute.return_value = mock_result

    mock_engine_connect = MagicMock()
    mock_engine_connect.__enter__.return_value = mock_conn
    mock_engine_connect.__exit__.return_value = None

    with patch.object(repo.engine, "connect", return_value=mock_engine_connect):
        result = repo.get_context(team_number=10, game_name=None)

    args, kwargs = mock_conn.execute.call_args
    executed_sql = str(args[0])
    params = args[1]

    assert "LOWER(metadata) LIKE LOWER(:team_filter)" in executed_sql
    assert "LOWER(metadata) LIKE LOWER(:general_filter)" in executed_sql
    assert params["team_filter"] == "%team 10%"
    assert params["general_filter"] == "%general%"

    assert result == [
        {
            "id": 2,
            "source": "source2",
            "content": "content2",
            "metadata": "metadata2",
            "embedding": [0.3, 0.4],
        }
    ]
