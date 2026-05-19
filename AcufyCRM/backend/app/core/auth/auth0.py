"""Auth0 JWT validation with JWKS caching.

The Auth0 Action must set:
  event.accessToken.setCustomClaim('https://acufy.crm/app_metadata', {
      team_id: event.user.app_metadata.team_id,
      role: event.user.app_metadata.role,
  });
"""
from __future__ import annotations

import time
from typing import Any

import httpx
import jwt
from jwt.algorithms import RSAAlgorithm

from app.core.config import settings

# ── JWKS cache ───────────────────────────────────────────────────────────────
_jwks_cache: dict[str, Any] | None = None
_jwks_fetched_at: float = 0.0
_JWKS_TTL_SECONDS = 3600

_APP_METADATA_CLAIM = "https://acufy.crm/app_metadata"


async def _get_jwks() -> dict[str, Any]:
    """Fetch and cache Auth0 JWKS (JSON Web Key Set)."""
    global _jwks_cache, _jwks_fetched_at  # noqa: PLW0603

    now = time.monotonic()
    if _jwks_cache is not None and (now - _jwks_fetched_at) < _JWKS_TTL_SECONDS:
        return _jwks_cache

    jwks_url = f"https://{settings.auth0_domain}/.well-known/jwks.json"
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(jwks_url)
        response.raise_for_status()

    _jwks_cache = response.json()
    _jwks_fetched_at = now
    return _jwks_cache  # type: ignore[return-value]


async def decode_auth0_token(token: str) -> dict[str, Any]:
    """Validate an Auth0 JWT and return the decoded payload.

    Raises:
        jwt.InvalidTokenError: if the token is invalid, expired, or untrusted.
    """
    jwks = await _get_jwks()

    unverified_header = jwt.get_unverified_header(token)
    kid = unverified_header.get("kid")

    public_key: Any = None
    for key_data in jwks.get("keys", []):
        if key_data.get("kid") == kid:
            public_key = RSAAlgorithm.from_jwk(key_data)
            break

    if public_key is None:
        raise jwt.InvalidKeyError(f"Public key not found for kid={kid!r}")

    payload: dict[str, Any] = jwt.decode(
        token,
        key=public_key,
        algorithms=["RS256"],
        audience=settings.auth0_audience,
        issuer=f"https://{settings.auth0_domain}/",
        options={"verify_exp": True, "verify_iat": True},
    )
    return payload


def extract_app_metadata(payload: dict[str, Any]) -> dict[str, Any]:
    """Return the ``app_metadata`` custom claim dict from a decoded JWT payload."""
    return payload.get(_APP_METADATA_CLAIM, {})

