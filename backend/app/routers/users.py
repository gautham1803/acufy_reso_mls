"""Users API endpoints."""
import os
import re
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.user import UserRegister, UserLogin, UserProfile, LoginResponse, UserPreferences
from app.models.user import User
from app.models.user_activity import UserActivity
from app.services.jwt_service import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    get_user_id_from_token,
)

router = APIRouter(prefix="/api/v1/users", tags=["users"])


async def get_current_user(
    authorization: str = Header(...), db: AsyncSession = Depends(get_db)
) -> User:
    """Dependency to get current user from JWT token."""
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid auth scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    user_id = get_user_id_from_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()

    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")

    return user


@router.post("/register", response_model=APIResponse[LoginResponse])
async def register(user_data: UserRegister, db: AsyncSession = Depends(get_db)):
    """Create account."""
    # Check if email/username already exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalars().first():
        raise HTTPException(status_code=409, detail="Email already registered")

    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalars().first():
        raise HTTPException(status_code=409, detail="Username already taken")

    # Create new user
    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hash_password(user_data.password),
        first_name=user_data.first_name,
        last_name=user_data.last_name,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # Fire lead event to CRM for new user signup
    try:
        from app.services.crm_emitter import fire_lead_event
        fire_lead_event({
            "acufy_user_id": user.id,
            "event_type": "sign_up",
            "email": user.email,
            "phone": user.phone,
            "name": f"{user.first_name or ''} {user.last_name or ''}".strip() or user.username,
        })
    except Exception:
        pass  # CRM ingestion is best-effort

    # Generate tokens
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    return APIResponse(
        data=LoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            user=UserProfile.from_orm(user),
        )
    )


@router.post("/login", response_model=APIResponse[LoginResponse])
async def login(credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    """JWT login."""
    result = await db.execute(select(User).where(User.email == credentials.email))
    user = result.scalars().first()

    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Update last_login
    user.last_login = datetime.utcnow()
    await db.commit()

    # Generate tokens
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    return APIResponse(
        data=LoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            user=UserProfile.from_orm(user),
        )
    )


@router.get("/me", response_model=APIResponse[UserProfile])
async def get_profile(user: User = Depends(get_current_user)):
    """Get current user profile."""
    return APIResponse(data=UserProfile.from_orm(user))


@router.put("/me/preferences", response_model=APIResponse[UserProfile])
async def update_preferences(
    preferences: UserPreferences, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Update user preferences."""
    user.preferred_location = preferences.preferred_location or user.preferred_location
    user.price_range_min = preferences.price_range_min or user.price_range_min
    user.price_range_max = preferences.price_range_max or user.price_range_max
    user.bedrooms_min = preferences.bedrooms_min or user.bedrooms_min
    user.preferred_property_types = preferences.preferred_property_types or user.preferred_property_types
    await db.commit()
    await db.refresh(user)
    return APIResponse(data=UserProfile.from_orm(user))


@router.get("/me/favourites")
async def get_favourites(
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Get saved favourites (listing IDs)."""
    result = await db.execute(
        select(UserActivity).where(
            (UserActivity.user_id == user.id) & (UserActivity.event_type == "favourite_add")
        )
    )
    activities = result.scalars().all()
    listing_ids = [a.listing_id for a in activities if a.listing_id]
    return APIResponse(data={"listing_ids": listing_ids})


@router.post("/me/favourites/{listing_id}", response_model=APIResponse[dict])
async def add_favourite(
    listing_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Add favourite listing."""
    activity = UserActivity(
        user_id=user.id,
        session_id="web",
        event_type="favourite_add",
        listing_id=listing_id,
    )
    db.add(activity)
    await db.commit()

    # Emit lead event to CRM
    from app.services.crm_emitter import fire_lead_event
    fire_lead_event({
        "acufy_user_id": user.id,
        "event_type": "saved_property",
        "listing_id": listing_id,
        "email": user.email,
        "phone": user.phone,
        "name": user.full_name or user.username,
    })

    return APIResponse(data={"status": "added"})


@router.delete("/me/favourites/{listing_id}", response_model=APIResponse[dict])
async def remove_favourite(
    listing_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Remove favourite listing."""
    await db.execute(
        delete(UserActivity).where(
            (UserActivity.user_id == user.id)
            & (UserActivity.event_type == "favourite_add")
            & (UserActivity.listing_id == listing_id)
        )
    )
    await db.commit()
    return APIResponse(data={"status": "removed"})


class SaveInterestRequest(BaseModel):
    email: str | None = None
    name: str | None = None


@router.post("/listings/{listing_id}/save-interest", response_model=APIResponse[dict])
async def save_interest_public(
    listing_id: int,
    body: SaveInterestRequest = SaveInterestRequest(),
    authorization: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
):
    """Public endpoint — fires a CRM lead event when a visitor saves a listing.

    Works for both authenticated and unauthenticated users. If a valid token is
    provided the user's real name/email are used; otherwise the body values (or
    a generic fallback) are used.
    """
    email = body.email
    name = body.name
    acufy_user_id: int | None = None

    # Try to resolve identity from JWT if present — best-effort, never blocks
    if authorization:
        try:
            uid = get_user_id_from_token(authorization.removeprefix("Bearer ").strip())
            if uid:
                user_row = await db.execute(select(User).where(User.id == uid))
                user_obj = user_row.scalar_one_or_none()
                if user_obj:
                    acufy_user_id = user_obj.id
                    email = email or user_obj.email
                    name = name or user_obj.full_name or user_obj.username
        except Exception:
            pass  # expired/invalid token — proceed anonymously

    from app.services.crm_emitter import fire_lead_event
    fire_lead_event({
        "acufy_user_id": acufy_user_id,
        "event_type": "saved_property",
        "listing_id": listing_id,
        "email": email,
        "name": name,
    })

    return APIResponse(data={"status": "tracked"})


@router.get("/me/searches")
async def get_saved_searches(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get saved searches."""
    from app.models.saved_searches import SavedSearches

    result = await db.execute(select(SavedSearches).where(SavedSearches.user_id == user.id))
    searches = result.scalars().all()
    return APIResponse(data=[{"id": s.id, "name": s.name, "filters": s.filters} for s in searches])


class GoogleOAuthRequest(BaseModel):
    id_token: str


@router.post("/google-oauth", response_model=APIResponse[LoginResponse])
async def google_oauth(payload: GoogleOAuthRequest, db: AsyncSession = Depends(get_db)):
    """Sign in or register via Google access token."""
    import httpx
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {payload.id_token}"},
            )
        if resp.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid Google token")
        idinfo = resp.json()
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid Google token")

    email: str = idinfo.get("email", "")
    name: str = idinfo.get("name", "")
    if not email:
        raise HTTPException(status_code=400, detail="No email in Google token")

    # Find or create user
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalars().first()

    if not user:
        # Derive username from email local part, strip non-alphanumeric
        base = re.sub(r"[^a-z0-9]", "", email.split("@")[0].lower()) or "user"
        username = base
        suffix = 1
        while (await db.execute(select(User).where(User.username == username))).scalars().first():
            username = f"{base}{suffix}"
            suffix += 1

        first, *rest = (name.split() + [""])[:2]
        user = User(
            email=email,
            username=username,
            hashed_password=hash_password(os.urandom(32).hex()),
            first_name=first,
            last_name=" ".join(rest) if rest else "",
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

        # Fire CRM lead event for new Google OAuth signup
        try:
            from app.services.crm_emitter import fire_lead_event
            fire_lead_event({
                "acufy_user_id": user.id,
                "event_type": "sign_up",
                "email": email,
                "name": name or email.split("@")[0],
            })
        except Exception:
            pass  # CRM ingestion is best-effort

    user.last_login = datetime.utcnow()
    await db.commit()

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)
    return APIResponse(
        data=LoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            user=UserProfile.from_orm(user),
        )
    )


@router.get("/me/tours")
async def get_tour_requests(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get tour requests."""
    from app.models.tour_requests import TourRequests

    result = await db.execute(select(TourRequests).where(TourRequests.user_id == user.id))
    tours = result.scalars().all()
    return APIResponse(
        data=[
            {
                "id": t.id,
                "listing_id": t.listing_id,
                "status": t.status,
                "preferred_date": t.preferred_date.isoformat() if t.preferred_date else None,
            }
            for t in tours
        ]
    )
