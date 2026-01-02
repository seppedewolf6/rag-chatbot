from unittest.mock import patch
import os
from app.infrastructure.auth.api_key_config import ApiKeyConfig
from app.infrastructure.auth.verify_api_key import verify_api_key
import pytest
from fastapi import HTTPException


class TestApiKeyConfig:
    def test_load_keys_success(self):
        mock_env = {
            "API_KEY_AI_TEAM": "secret-ai-123",
            "API_KEY_IAO_7": "secret-iao-7"
        }

        with patch.dict(os.environ, mock_env):
            config = ApiKeyConfig.get_instance()

            assert config.is_valid_key("secret-ai-123") is True
            assert config.get_team_by_key("secret-ai-123") == "team-ai"
            assert "team-iao-7" in config.configured_teams

    def test_get_team_by_valid_key(self):
        with patch.dict('os.environ', {'API_KEY_AI_TEAM': 'test_valid_key_123'}):
            ApiKeyConfig._instance = None
            config = ApiKeyConfig.get_instance()

            result = config.get_team_by_key('test_valid_key_123')
            assert result == 'team-ai'

    def test_get_team_by_invalid_key_returns_none(self):
        ApiKeyConfig._instance = None
        config = ApiKeyConfig.get_instance()

        result = config.get_team_by_key('deze_key_bestaat_niet')
        assert result is None

class TestVerifyApiKey:
    def test_valid_api_key_returns_team_name(self):
        with patch.dict('os.environ', {'API_KEY_AI_TEAM': 'my_secret_key'}):
            ApiKeyConfig._instance = None

            result = verify_api_key(x_api_key='my_secret_key')
            assert result == 'team-ai'

    def test_invalid_api_key_raises_401(self):
        ApiKeyConfig._instance = None

        with pytest.raises(HTTPException) as exc_info:
            verify_api_key(x_api_key='foute_key_12345')

        assert exc_info.value.status_code == 401
        assert exc_info.value.detail['error'] == 'Ongeldige API key'

    def test_missing_api_key_raises_401(self):
        with pytest.raises(HTTPException) as exc_info:
            verify_api_key(x_api_key=None)

        assert exc_info.value.status_code == 401
        assert exc_info.value.detail['error'] == 'API key ontbreekt'

    def test_empty_api_key_raises_401(self):
        with pytest.raises(HTTPException) as exc_info:
            verify_api_key(x_api_key='')

        assert exc_info.value.status_code == 401
        assert exc_info.value.detail['error'] == 'API key ontbreekt'