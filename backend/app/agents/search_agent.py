"""NLP search agent using OpenAI function calling directly."""
import json
import logging
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a real estate search assistant. Extract structured search parameters from the user's query.

Return a JSON object with these optional fields:
- city: city name (string)
- state: 2-letter state code (e.g. "TX", "IL", "CA")
- min_price: minimum price as integer (convert "500k" → 500000, "1.5m" → 1500000)
- max_price: maximum price as integer
- beds_min: minimum bedrooms as integer
- beds_max: maximum bedrooms as integer — if user says exactly "3 bed" or "3 bedroom", set both beds_min AND beds_max to 3
- baths_min: minimum bathrooms as float
- property_type: ONLY use when explicitly mentioned. Use exactly: "Single Family Residence" for house/home/SFR, "Condominium" for condo/apartment, "Townhouse" for townhouse, "Multi Family" for duplex/multi-family, "Land" for lot/land
- status: one of "Active", "Pending", "Closed"
- sort: one of "recommended", "price_asc", "price_desc", "newest"

IMPORTANT: Only include fields that are clearly specified. Do NOT infer property_type from vague terms like "house" — omit it unless the user is specific about the type.
When user says "3 bed" or "3 bedroom", set beds_min=3 AND beds_max=3. When user says "3+ beds" or "at least 3 beds", set only beds_min=3.
Return ONLY valid JSON with no explanation."""

FILTER_TOOL = {
    "type": "function",
    "function": {
        "name": "search_listings",
        "description": "Search MLS listings with extracted filters",
        "parameters": {
            "type": "object",
            "properties": {
                "city":          {"type": "string"},
                "state":         {"type": "string"},
                "min_price":     {"type": "integer"},
                "max_price":     {"type": "integer"},
                "beds_min":      {"type": "integer"},
                "beds_max":      {"type": "integer"},
                "baths_min":     {"type": "number"},
                "property_type": {"type": "string"},
                "status":        {"type": "string"},
                "sort":          {"type": "string"},
            },
        },
    },
}


async def _extract_filters(query: str) -> dict:
    """Use OpenAI function calling to extract search filters from natural language."""
    import openai
    client = openai.AsyncOpenAI(api_key=settings.openai_api_key)

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": query},
        ],
        tools=[FILTER_TOOL],
        tool_choice={"type": "function", "function": {"name": "search_listings"}},
        temperature=0,
        max_tokens=200,
    )

    tool_call = response.choices[0].message.tool_calls
    if tool_call:
        return json.loads(tool_call[0].function.arguments)
    return {}


async def run_search_agent(query: str, db: AsyncSession) -> dict:
    """Run NLP search: extract filters → query DB → return listings + summary."""
    try:
        filters = await _extract_filters(query)
        logger.info(f"NLP filters for '{query}': {filters}")
    except Exception as e:
        logger.error(f"Filter extraction error: {e}")
        filters = {}

    try:
        from app.services.listing import ListingService
        listing_pairs, total = await ListingService.search_listings(
            db,
            city=filters.get("city"),
            state=filters.get("state"),
            min_price=filters.get("min_price"),
            max_price=filters.get("max_price"),
            beds_min=filters.get("beds_min"),
            beds_max=filters.get("beds_max"),
            baths_min=filters.get("baths_min"),
            property_type=filters.get("property_type"),
            status=filters.get("status"),
            sort=filters.get("sort", "price_asc"),
            offset=0,
            limit=10,
        )

        result_list = [
            {
                "id": prop.id,
                "address": prop.unparsed_address or " ".join(filter(None, [prop.street_number, prop.street_name, prop.street_suffix])) or "",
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

        filter_desc = []
        if filters.get("city"):     filter_desc.append(filters["city"])
        if filters.get("state"):    filter_desc.append(filters["state"])
        if filters.get("beds_min"): filter_desc.append(f"{filters['beds_min']}+ beds")
        if filters.get("max_price"):filter_desc.append(f"under ${filters['max_price']:,}")
        if filters.get("min_price"):filter_desc.append(f"over ${filters['min_price']:,}")

        if result_list:
            summary = f"Found {total} listing{'s' if total != 1 else ''}"
            if filter_desc:
                summary += " matching " + ", ".join(filter_desc)
            summary += f". Showing top {len(result_list)}."
        else:
            summary = "No listings found"
            if filter_desc:
                summary += " for " + ", ".join(filter_desc)
            summary += ". Try broadening your search."

        return {"listings": result_list, "summary": summary, "query": query, "filters": filters}

    except Exception as e:
        logger.error(f"Search agent DB error: {e}")
        return {"listings": [], "summary": "", "query": query, "filters": filters, "error": str(e)}
