"""
API Key Header Authentication Dependency
"""

import os
import secrets
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

API_KEY_HEADER_NAME = "X-API-Key"
DEFAULT_API_KEY = os.getenv("API_KEY", "codomax-dev-key-2026")

api_key_scheme = APIKeyHeader(
    name=API_KEY_HEADER_NAME,
    auto_error=False,
    description="Pass your API key in the `X-API-Key` header (default dev key: `codomax-dev-key-2026`).",
)


def verify_api_key(api_key: str | None = Security(api_key_scheme)) -> str:
    """Validate incoming X-API-Key header using constant-time comparison."""
    expected_key = os.getenv("API_KEY", DEFAULT_API_KEY)
    if not api_key or not secrets.compare_digest(api_key, expected_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Key. Provide a valid 'X-API-Key' header.",
        )
    return api_key
