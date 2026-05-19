"""Recommendations API endpoints."""
import logging
import random
import time
from typing import Any, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func as sqlfunc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db, get_mls_db
from app.schemas.common import APIResponse

router = APIRouter(prefix="/api/v1/recommendations", tags=["recommendations"])
logger = logging.getLogger(__name__)

# Simple cache for market insights (5-min TTL)
_insights_cache: dict[str, tuple[Any, float]] = {}


def _listing_pair_to_dict(prop, photo_url: str | None) -> dict:
    """Convert a (Property, photo_url) pair to a serialisable dict."""
    from app.routers.listings import _build_address
    return {
        "id": prop.id,
        "address": _build_address(prop),
        "city": prop.city or "",
        "state": prop.state_or_province or "",
        "price": int(prop.list_price) if prop.list_price else 0,
        "beds": int(prop.bedrooms) if prop.bedrooms else 0,
        "baths": float(prop.bathrooms_full) if prop.bathrooms_full else 0.0,
        "sqft": int(prop.living_area) if prop.living_area else 0,
        "status": prop.status or "",
        "property_type": prop.property_type or "",
        "image_url": photo_url,
    }


# Cities rotated on each anonymous feed request so the page looks "live"
_ANON_CITIES = ["Chicago", "Dallas", "Austin", "Naperville"]


@router.get("/feed", response_model=APIResponse[Any])
async def get_feed(
    user_id: Optional[int] = Query(None, description="User ID for personalized recommendations"),
    app_db: AsyncSession = Depends(get_db),
    mls_db: AsyncSession = Depends(get_mls_db),
):
    """
    Get personalised listing feed.
    Anonymous users get a rotating curated feed; logged-in users get AI-personalised picks.
    """
    from app.services.listing import ListingService

    if user_id is None:
        # Rotate city each request so the page looks different on refresh
        city = random.choice(_ANON_CITIES)
        sort = random.choice(["newest", "recommended", "price_desc"])
        try:
            pairs, _ = await ListingService.search_listings(
                mls_db, city=city, sort=sort, limit=16, offset=0,
            )
            # Prefer listings that have a photo
            with_photo = [(p, url) for p, url in pairs if url]
            chosen = (with_photo or pairs)[:12]
            data = [_listing_pair_to_dict(p, url) for p, url in chosen]
            return APIResponse(data={
                "recommendations": data,
                "personalized": False,
                "summary": f"Top picks in {city} and surrounding markets.",
            })
        except Exception as e:
            logger.error(f"Anonymous feed error: {e}", exc_info=True)
            return APIResponse(data={"recommendations": [], "personalized": False})

    try:
        from app.agents.reco_agent import run_reco_agent
        result = await run_reco_agent(user_id, app_db, mls_db)
        return APIResponse(data={**result, "personalized": True})
    except Exception as e:
        logger.error(f"Personalised feed error: {e}", exc_info=True)
        return APIResponse(data={"recommendations": [], "personalized": False, "error": str(e)})


@router.get("/market-insights", response_model=APIResponse[Any])
async def get_market_insights(
    mls_db: AsyncSession = Depends(get_mls_db),
):
    """
    Return live average price, listing count, and a simple trend score per city.
    Cached for 5 minutes to avoid repeated queries.
    """
    cache_key = "market_insights"
    cached = _insights_cache.get(cache_key)
    if cached and time.monotonic() < cached[1]:
        return APIResponse(data=cached[0])

    from app.models.property import Property
    CITIES = [
        ("Chicago",    "IL", "blue"),
        ("Dallas",     "TX", "emerald"),
        ("Austin",     "TX", "orange"),
    ]

    results = []
    for city_name, state, color in CITIES:
        try:
            row = (await mls_db.execute(
                select(
                    sqlfunc.avg(Property.list_price),
                    sqlfunc.count(Property.id),
                    sqlfunc.avg(Property.year_built),
                ).where(
                    Property.city.ilike(f"%{city_name}%"),
                    Property.state_or_province.ilike(state),
                    Property.list_price.isnot(None),
                )
            )).first()

            avg_price = int(row[0]) if row and row[0] else 0
            count = int(row[1]) if row and row[1] else 0
            avg_year = int(row[2]) if row and row[2] else 2000

            # Derive a simple AI score from inventory & price activity
            if count > 500:
                inventory, score_base = "Low", 85
            elif count > 200:
                inventory, score_base = "Moderate", 78
            else:
                inventory, score_base = "High", 68

            # Vary score slightly by city fundamentals
            score_offset = {"Chicago": -3, "Dallas": 3, "Austin": -7}.get(city_name, 0)
            score = max(40, min(99, score_base + score_offset))

            results.append({
                "market": f"{city_name}, {state}",
                "city": city_name,
                "state": state,
                "color": color,
                "avg_price": avg_price,
                "listing_count": count,
                "inventory": inventory,
                "score": score,
                "avg_year_built": avg_year,
            })
        except Exception as e:
            logger.error(f"Market insights error for {city_name}: {e}")

    _insights_cache[cache_key] = (results, time.monotonic() + 300)
    return APIResponse(data=results)


@router.post("/event", response_model=APIResponse[Any])
async def track_event(
    user_id: Optional[int] = Query(None),
    listing_id: Optional[int] = Query(None),
    event_type: str = Query(..., description="view, favorite, search, tour_request"),
    session_id: Optional[str] = Query(None),
    app_db: AsyncSession = Depends(get_db),
):
    """Track a user interaction event for the recommendation engine."""
    import uuid
    from app.models.user_activity import UserActivity

    try:
        app_db.add(
            UserActivity(
                user_id=user_id,
                listing_id=listing_id,
                event_type=event_type,
                session_id=session_id or str(uuid.uuid4()),
                event_metadata={},
            )
        )
        await app_db.commit()

        # Fire CRM event when same listing is viewed 3+ times by the same user
        if user_id is not None and event_type == "view" and listing_id is not None:
            from app.models.user_activity import UserActivity as UA
            view_count = (await app_db.execute(
                select(sqlfunc.count(UA.id)).where(
                    (UA.user_id == user_id) &
                    (UA.listing_id == listing_id) &
                    (UA.event_type == "view")
                )
            )).scalar() or 0

            if view_count >= 3:
                from app.models.user import User as UserModel
                u = (await app_db.execute(
                    select(UserModel).where(UserModel.id == user_id)
                )).scalar_one_or_none()
                from app.services.crm_emitter import fire_lead_event
                fire_lead_event({
                    "acufy_user_id": user_id,
                    "event_type": "multiple_views",
                    "listing_id": listing_id,
                    "email": u.email if u else None,
                    "phone": u.phone if u else None,
                    "name": (u.full_name or u.username) if u else None,
                })

        return APIResponse(data={"tracked": True, "event_type": event_type})
    except Exception as e:
        return APIResponse(data={"tracked": False, "error": str(e)})


@router.get("/similar-users", response_model=APIResponse[Any])
async def get_similar_users(
    user_id: int = Query(...),
    limit: int = Query(6, ge=1, le=20),
    app_db: AsyncSession = Depends(get_db),
    mls_db: AsyncSession = Depends(get_mls_db),
):
    """
    Get listings favoured by users with similar preference vectors.
    Uses cosine similarity on stored user preference vectors.
    """
    from sqlalchemy import select
    from app.models.user_preference_vectors import UserPreferenceVectors
    from app.models.user_activity import UserActivity

    try:
        # Get current user's preference vector
        result = await app_db.execute(
            select(UserPreferenceVectors).where(UserPreferenceVectors.user_id == user_id)
        )
        user_pref = result.scalars().first()

        if not user_pref or not user_pref.preference_vector:
            return APIResponse(data={"listings": [], "reason": "no_preference_vector"})

        # Get all other users' preference vectors
        result = await app_db.execute(
            select(UserPreferenceVectors).where(UserPreferenceVectors.user_id != user_id)
        )
        all_prefs = result.scalars().all()

        if not all_prefs:
            return APIResponse(data={"listings": [], "reason": "no_other_users"})

        # Find most similar users by cosine similarity
        def cosine_sim(a, b) -> float:
            dot = sum(x * y for x, y in zip(a, b))
            na = sum(x * x for x in a) ** 0.5
            nb = sum(x * x for x in b) ** 0.5
            return dot / (na * nb) if na and nb else 0.0

        scored = sorted(
            [(p.user_id, cosine_sim(user_pref.preference_vector, p.preference_vector))
             for p in all_prefs if p.preference_vector],
            key=lambda x: x[1],
            reverse=True,
        )[:5]

        if not scored:
            return APIResponse(data={"listings": [], "reason": "no_similar_users"})

        similar_user_ids = [uid for uid, _ in scored]

        # Get listing IDs those users favorited
        activity_result = await app_db.execute(
            select(UserActivity.listing_id)
            .where(
                UserActivity.user_id.in_(similar_user_ids),
                UserActivity.event_type == "favorite",
                UserActivity.listing_id.isnot(None),
            )
            .distinct()
            .limit(limit)
        )
        listing_ids = [row[0] for row in activity_result.all()]

        if not listing_ids:
            return APIResponse(data={"listings": [], "reason": "no_favorites_from_similar_users"})

        # Fetch those listings from MLS
        from sqlalchemy import select as sa_select
        from app.models.property import Property
        listings_result = await mls_db.execute(
            sa_select(Property).where(Property.id.in_(listing_ids))
        )
        listings = listings_result.scalars().all()

        data = [
            {
                "id": l.id,
                "address": l.unparsed_address or "",
                "city": l.city or "",
                "state": l.state_or_province or "",
                "price": int(l.list_price) if l.list_price else 0,
                "beds": int(l.bedrooms) if l.bedrooms else 0,
                "baths": float(l.bathrooms_full) if l.bathrooms_full else 0.0,
                "sqft": int(l.living_area) if l.living_area else 0,
                "status": l.status or "",
            }
            for l in listings
        ]

        return APIResponse(data={"listings": data})

    except Exception as e:
        return APIResponse(data={"listings": [], "error": str(e)})
