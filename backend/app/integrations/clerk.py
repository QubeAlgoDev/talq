"""Clerk auth integration — JWT verification and user sync."""

from __future__ import annotations

import logging
from typing import Any

import httpx
from jose import JWTError, jwt
from jose.backends import RSAKey

from app.config import settings

logger = logging.getLogger(__name__)

_jwks_cache: dict[str, Any] | None = None


async def _fetch_jwks() -> dict[str, Any]:
    """Fetch Clerk's JWKS (JSON Web Key Set) for JWT verification."""
    global _jwks_cache
    if _jwks_cache:
        return _jwks_cache

    async with httpx.AsyncClient() as client:
        response = await client.get(settings.clerk_jwks_url)
        response.raise_for_status()
        _jwks_cache = response.json()
        return _jwks_cache


async def verify_clerk_token(token: str) -> dict[str, Any]:
    """Verify a Clerk JWT and return the decoded claims.

    Returns dict with at least 'sub' (Clerk user ID) and 'email'.
    Raises JWTError on invalid/expired tokens.
    """
    jwks = await _fetch_jwks()

    # Find the signing key
    unverified_header = jwt.get_unverified_header(token)
    kid = unverified_header.get("kid")

    rsa_key: dict[str, str] = {}
    for key in jwks.get("keys", []):
        if key["kid"] == kid:
            rsa_key = {
                "kty": key["kty"],
                "kid": key["kid"],
                "use": key["use"],
                "n": key["n"],
                "e": key["e"],
            }
            break

    if not rsa_key:
        raise JWTError("Unable to find matching signing key")

    payload = jwt.decode(
        token,
        rsa_key,
        algorithms=["RS256"],
        options={"verify_aud": False},
    )
    return payload


def invalidate_jwks_cache() -> None:
    """Force re-fetch of JWKS on next verification."""
    global _jwks_cache
    _jwks_cache = None
