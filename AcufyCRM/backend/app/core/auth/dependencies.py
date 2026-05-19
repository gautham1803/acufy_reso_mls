"""FastAPI auth dependencies — get_current_user, get_db_for_user, require_role."""
from __future__ import annotations

import hmac
from collections.abc import AsyncGenerator
from dataclasses import dataclass
from typing import Annotated, Any
from uuid import UUID

import structlog
from fastapi import Depends, Header, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth.auth0 import decode_auth0_token, extract_app_metadata
from app.core.config import settings
from app.core.db import get_db, get_tenant_db
from app.models.user import User, UserRole

logger: structlog.BoundLogger = structlog.get_logger(__name__)

_bearer_scheme = HTTPBearer(auto_error=True)


# ── Authenticated caller ──────────────────────────────────────────────────────
@dataclass
class CurrentUser:
    """Lightweight representation of the authenticated caller, populated from JWT + DB upsert."""

    sub: str
    email: str
    team_id: UUID
    role: UserRole
    user_id: UUID
    raw_claims: dict[str, Any]

    def __repr__(self) -> str:  # pragma: no cover
        return f"<CurrentUser sub={self.sub!r} role={self.role!r} team={self.team_id!r}>"


# ── Core dependency ───────────────────────────────────────────────────────────
async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Security(_bearer_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CurrentUser:
    """Validate the Bearer JWT, upsert the User row, and return a CurrentUser.

    Flow:
    1. Decode + verify JWT via Auth0 JWKS
    2. Extract team_id + role from ``https://acufy.crm/app_metadata`` custom claim
    3. Find-or-create the User row keyed on ``auth0_sub``
    4. Return CurrentUser with resolved UUID identifiers

    Raises 401 on bad/expired token; 403 if team_id is missing from claims.
    """
    token = credentials.credentials

    try:
        payload = await decode_auth0_token(token)
    except Exception as exc:
        logger.warning("auth.token_invalid", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    app_meta = extract_app_metadata(payload)
    raw_team_id: str | None = app_meta.get("team_id")
    raw_role: str = app_meta.get("role", UserRole.rep.value)

    auth0_sub: str = payload["sub"]
    email: str = payload.get("email", "")
    full_name: str = payload.get("name", email)

    # Resolve team_id: prefer JWT claim, fall back to DB record, then default tenant
    team_id: UUID | None = None
    if raw_team_id:
        try:
            team_id = UUID(raw_team_id)
        except ValueError:
            pass

    # Upsert: find by auth0_sub, create if absent
    result = await db.execute(select(User).where(User.auth0_sub == auth0_sub))
    user: User | None = result.scalar_one_or_none()

    if team_id is None:
        if user is not None:
            team_id = user.team_id
        else:
            # Brand-new user, no claim — assign to default team
            from app.core.config import settings as _settings
            _default = getattr(_settings, "default_tenant_id", None)
            if _default:
                try:
                    team_id = UUID(_default)
                except ValueError:
                    pass

    if team_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Token missing team_id in app_metadata",
        )

    try:
        role = UserRole(raw_role)
    except ValueError:
        role = UserRole.rep

    if user is None:
        user = User(
            auth0_sub=auth0_sub,
            team_id=team_id,
            email=email,
            full_name=full_name,
            role=role,
            is_active=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        logger.info("auth.user_created", sub=auth0_sub, team_id=str(team_id))
    else:
        # Sync email from Auth0 on every request; role is managed in DB (not overwritten from JWT)
        if user.email != email:
            user.email = email
            await db.commit()
            await db.refresh(user)

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated",
        )

    return CurrentUser(
        sub=auth0_sub,
        email=email,
        team_id=user.team_id,
        role=user.role,
        user_id=user.id,
        raw_claims=payload,
    )


# ── Tenant-scoped DB dependency ───────────────────────────────────────────────
async def get_db_for_user(
    user: Annotated[CurrentUser, Depends(get_current_user)],
) -> AsyncGenerator[AsyncSession, None]:
    """Yield an RLS-scoped DB session for the current user's team."""
    async for session in get_tenant_db(user.team_id):
        yield session


# ── Role-based dependency factory ────────────────────────────────────────────
def require_role(*allowed_roles: UserRole) -> Any:
    """Return a FastAPI dependency that enforces one of the given UserRole values.

    Usage::
        @router.delete("/{id}", dependencies=[Depends(require_role(UserRole.admin))])
    """

    async def _check_role(
        user: Annotated[CurrentUser, Depends(get_current_user)],
    ) -> CurrentUser:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of roles: {[r.value for r in allowed_roles]}",
            )
        return user

    return _check_role


# ── Ingest API Key — for server-to-server calls from AcufyHomes ──────────────
async def verify_ingest_api_key(
    x_crm_api_key: Annotated[str, Header(alias="X-CRM-API-Key")],
) -> None:
    """Validate the shared API key used by AcufyHomes to push lead events.

    Uses constant-time comparison to prevent timing attacks.
    """
    expected = settings.crm_ingest_api_key
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Lead ingestion not configured (CRM_INGEST_API_KEY missing)",
        )
    if not hmac.compare_digest(x_crm_api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid ingest API key",
        )


# ── Convenience type aliases ──────────────────────────────────────────────────
AuthUser = Annotated[CurrentUser, Depends(get_current_user)]
TenantDB = Annotated[AsyncSession, Depends(get_db_for_user)]
AdminUser = Annotated[CurrentUser, Depends(require_role(UserRole.admin))]
ManagerUser = Annotated[CurrentUser, Depends(require_role(UserRole.admin, UserRole.manager))]
IngestKey = Depends(verify_ingest_api_key)
