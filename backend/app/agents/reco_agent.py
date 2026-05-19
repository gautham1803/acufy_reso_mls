"""Recommendation agent using OpenAI function calling directly."""
import json
import logging
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings

logger = logging.getLogger(__name__)

RECO_TOOL = {
    "type": "function",
    "function": {
        "name": "search_for_user",
        "description": "Search listings matching the user's preferences",
        "parameters": {
            "type": "object",
            "properties": {
                "city":          {"type": "string"},
                "state":         {"type": "string"},
                "min_price":     {"type": "integer"},
                "max_price":     {"type": "integer"},
                "beds_min":      {"type": "integer"},
                "property_type": {"type": "string"},
                "sort":          {"type": "string", "enum": ["recommended", "price_asc", "price_desc", "newest"]},
            },
        },
    },
}


async def _get_user_prefs(user_id: int, app_db: AsyncSession) -> dict:
    try:
        from app.models.user import User
        result = await app_db.execute(select(User).where(User.id == user_id))
        user = result.scalars().first()
        if not user:
            return {}
        prefs = {}
        if getattr(user, "preferred_location", None):
            prefs["city"] = user.preferred_location
        if getattr(user, "preferred_price_min", None):
            prefs["min_price"] = user.preferred_price_min
        if getattr(user, "preferred_price_max", None):
            prefs["max_price"] = user.preferred_price_max
        if getattr(user, "preferred_bedrooms", None):
            prefs["beds_min"] = user.preferred_bedrooms
        return prefs
    except Exception as e:
        logger.error(f"get_user_prefs error: {e}")
        return {}


async def run_reco_agent(user_id: int, app_db: AsyncSession, mls_db: AsyncSession) -> dict:
    """Run recommendation agent for a logged-in user."""
    import openai

    prefs = await _get_user_prefs(user_id, app_db)

    try:
        client = openai.AsyncOpenAI(api_key=settings.openai_api_key)

        pref_desc = json.dumps(prefs) if prefs else "no saved preferences"
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a real estate recommendation assistant. "
                        "Given user preferences, call search_for_user with appropriate filters. "
                        "For users with no preferences, use Dallas or Chicago as default city."
                    ),
                },
                {
                    "role": "user",
                    "content": f"User preferences: {pref_desc}. Find 8 good property recommendations.",
                },
            ],
            tools=[RECO_TOOL],
            tool_choice={"type": "function", "function": {"name": "search_for_user"}},
            temperature=0.2,
            max_tokens=200,
        )

        filters: dict = {}
        tool_calls = response.choices[0].message.tool_calls
        if tool_calls:
            filters = json.loads(tool_calls[0].function.arguments)
    except Exception as e:
        logger.error(f"Reco filter extraction error: {e}")
        filters = {"city": "Chicago"}

    try:
        from app.services.listing import ListingService

        listing_pairs, _ = await ListingService.search_listings(
            mls_db,
            city=filters.get("city"),
            state=filters.get("state"),
            min_price=filters.get("min_price"),
            max_price=filters.get("max_price"),
            beds_min=filters.get("beds_min"),
            property_type=filters.get("property_type"),
            sort=filters.get("sort", "recommended"),
            status="Active",
            offset=0,
            limit=8,
        )

        from app.routers.listings import _build_address
        result_list = [
            {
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
            for prop, photo_url in listing_pairs
        ]

        summary = f"Found {len(result_list)} properties"
        if prefs.get("city"):
            summary += f" in {prefs['city']}"
        summary += " matching your preferences." if prefs else " from top markets."

        return {"recommendations": result_list, "summary": summary, "user_id": user_id}

    except Exception as e:
        logger.error(f"Reco agent DB error: {e}")
        return {"recommendations": [], "summary": "", "user_id": user_id, "error": str(e)}
