import logging
from fastapi import Header, HTTPException, status
from app.infrastructure.auth.api_key_config import ApiKeyConfig

logger = logging.getLogger(__name__)

def verify_api_key(
    x_api_key: str = Header(
        default=None,
        alias="X-API-Key",
        description="API key voor authenticatie"
    )
) -> str:
    if not x_api_key:
        logger.warning("Request ontvangen zonder API key")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "API key ontbreekt", "hint": "Voeg header 'X-API-Key' toe"}
        )

    config = ApiKeyConfig.get_instance()
    team = config.get_team_by_key(x_api_key)

    if not team:
        logger.warning(f"Ongeldige API key geprobeerd")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "Ongeldige API key"}
        )

    return team