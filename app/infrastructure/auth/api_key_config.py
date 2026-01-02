import os
import logging
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

# Laad .env bij import
load_dotenv()
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TeamApiKey:
    team_name: str
    api_key: str


class ApiKeyConfig:
    _instance: Optional["ApiKeyConfig"] = None #privé attribuut van of type ApiKeyConfig of None

    # Mapping van team naam naar environment variable naam
    _TEAM_ENV_MAPPING = {
        "team-iao-7": "API_KEY_IAO_7",
        "team-iao-11": "API_KEY_IAO_11",
        "team-iao-15": "API_KEY_IAO_15",
        "team-iao-19": "API_KEY_IAO_19",
        "team-iao-22": "API_KEY_IAO_22",
        "team-ai": "API_KEY_AI_TEAM",
    }

    def __init__(self): #constructor
        self._keys: dict[str, TeamApiKey] = {} #lege dict initialiseren
        self._load_keys() # vult de lege dict met de api keys in de .env bestand

    def _load_keys(self) -> None:
        for team_name, env_var in self._TEAM_ENV_MAPPING.items():
            key_value = os.getenv(env_var)
            if key_value:
                self._keys[team_name] = TeamApiKey(
                    team_name=team_name,
                    api_key=key_value
                )
                logger.info(f"API key geladen voor: {team_name}")
            else:
                logger.warning(f"API key ontbreekt voor {team_name} (env: {env_var})")

    @classmethod
    def get_instance(cls) -> "ApiKeyConfig":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def get_team_by_key(self, api_key: str) -> Optional[str]:
        for team_key in self._keys.values():
            if team_key.api_key == api_key:
                return team_key.team_name
        return None

    def is_valid_key(self, api_key: str) -> bool:
        return self.get_team_by_key(api_key) is not None

    @property
    def configured_teams(self) -> list[str]:
        return list(self._keys.keys())