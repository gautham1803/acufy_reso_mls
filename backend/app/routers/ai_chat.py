"""AI Chat endpoints with streaming SSE responses."""
import json
import logging
from typing import Optional, List, Any
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db, get_mls_db
from app.schemas.common import APIResponse

router = APIRouter(prefix="/api/v1/ai-chat", tags=["ai-chat"])
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Neighborhood → zip code mappings for supported cities
# ---------------------------------------------------------------------------
NEIGHBORHOOD_ZIPS: dict[str, list[str]] = {
    # Chicago
    "lincoln park":      ["60614"],
    "lakeview":          ["60613", "60657"],
    "wicker park":       ["60622"],
    "logan square":      ["60647"],
    "hyde park":         ["60615"],
    "pilsen":            ["60608"],
    "west loop":         ["60661", "60607"],
    "south loop":        ["60605", "60616"],
    "river north":       ["60654"],
    "gold coast":        ["60610"],
    "streeterville":     ["60611"],
    "bucktown":          ["60647"],
    "rogers park":       ["60626"],
    "andersonville":     ["60640"],
    "uptown":            ["60640"],
    "ravenswood":        ["60625"],
    "edgewater":         ["60660"],
    "bronzeville":       ["60653"],
    "bridgeport":        ["60608"],
    "south shore":       ["60649"],
    "humboldt park":     ["60651"],
    # Dallas
    "uptown dallas":     ["75204", "75219"],
    "deep ellum":        ["75226"],
    "oak cliff":         ["75208", "75211"],
    "bishop arts":       ["75208"],
    "lakewood":          ["75214", "75218"],
    "east dallas":       ["75214"],
    "preston hollow":    ["75220", "75225"],
    "highland park":     ["75205"],
    "university park":   ["75205"],
    "design district":   ["75207"],
    "lower greenville":  ["75206"],
    "knox henderson":    ["75204", "75206"],
    "lake highlands":    ["75238", "75243"],
    # Austin
    "south congress":    ["78704"],
    "mueller":           ["78723"],
    "hyde park austin":  ["78751"],
    "east austin":       ["78702", "78721"],
    "the domain":        ["78758"],
    "barton hills":      ["78704"],
    "tarrytown":         ["78703"],
    "zilker":            ["78704"],
    "south lamar":       ["78704"],
    "north loop":        ["78751", "78752"],
    "clarksville":       ["78703"],
    "travis heights":    ["78704"],
    "allandale":         ["78757"],
    "crestview":         ["78757"],
    "cherrywood":        ["78722"],
}

CITY_NEIGHBORHOODS: dict[str, list[str]] = {
    # DFW Metroplex — sourced from MLS active listings
    "frisco":        ["Eldorado Heights", "Willow Bend", "Richwoods", "Starwood", "Lexington", "Shaddock Park", "Hunters Creek", "Hillcrest Forest"],
    "plano":         ["Plantation Resort", "Westridge", "Panther Creek Estates", "Hillcrest Forest", "Willow Bend", "Lexington", "Champions Circle", "Dominion of Pleasant Valley"],
    "mckinney":      ["Willow Bend", "Champions Circle", "Frisco Lakes", "Richwoods", "Starwood", "Lakewood at Stonebriar", "Eldorado Heights", "Dominion of Pleasant Valley"],
    "allen":         ["Phillips Creek Ranch", "Stonebriar", "Shaddock Park", "Hillcrest Forest", "Frisco Lakes", "Lexington", "Lakewood at Stonebriar", "Champions Circle"],
    "prosper":       ["Stonebriar", "Hunters Creek", "Richwoods", "Frisco Lakes", "Plantation Resort", "Lakewood at Stonebriar", "Panther Creek Estates", "Eldorado Heights"],
    "celina":        ["Plantation Resort", "Starwood", "Lexington", "Hillcrest Forest", "Champions Circle", "Shaddock Park", "Dominion of Pleasant Valley", "Richwoods"],
    "denton":        ["Valley Oaks", "Harvest", "Lantana", "Flower Mound Ranch", "Cane Mill", "Robson Ranch", "Union Park", "Bridlewood"],
    "arlington":     ["Berkeley Place", "Sycamore Heights", "Creekside Estates", "Ridgmar", "Heritage Trace", "Hulen Bend", "Fossil Creek Ranch", "Mistletoe Heights"],
    "irving":        ["Sunnyvale Estates", "Lakewood Heights", "Turtle Creek", "Preston Hollow", "White Rock Estates", "Northwood Hills", "Casa Linda", "Buckner Terrace"],
    "garland":       ["Casa Linda", "Northwood Hills", "Buckner Terrace", "Turtle Creek", "White Rock Estates", "Sunnyvale Estates", "Lakewood Heights", "Merriman Park"],
    "richardson":    ["University Park Estates", "Merriman Park", "Northwood Hills", "Sunnyvale Estates", "Lakewood Heights", "Highland Park Village", "Oak Cliff Estates", "White Rock Estates"],
    "carrollton":    ["Preston Hollow", "Casa Linda", "Northwood Hills", "University Park Estates", "Buckner Terrace", "White Rock Estates", "Merriman Park", "Midway Hollow"],
    "lewisville":    ["Robson Ranch", "Rayzor Ranch", "Lantana", "Canyon Falls", "Valley Oaks", "Union Park", "Savannah", "Oakmont"],
    "flower mound":  ["Shiloh Ranch", "Wellington", "Flower Mound Ranch", "Oakmont", "Savannah", "Union Park", "Cane Mill", "Valley Oaks"],
    "southlake":     ["Chapel Hill", "Creekside Estates", "Hulen Bend", "Berkeley Place", "Monticello", "Tanglewood Estates", "Meadowbrook", "Fossil Creek Ranch"],
    "keller":        ["Westcliff", "Mistletoe Heights", "Hulen Bend", "Creekside Estates", "Tanglewood Estates", "Heritage Trace", "Meadowbrook", "Berkeley Place"],
    "dallas":        ["Turtle Creek", "Northwood Hills", "University Park Estates", "Buckner Terrace", "Lake Highlands", "Highland Park Village", "Casa Linda", "Merriman Park"],
    "fort worth":    ["Ridgmar", "Tanglewood Estates", "Ryan Place", "Sycamore Heights", "Heritage Trace", "Westcliff", "Creekside Estates", "Mistletoe Heights"],
    # Austin metro
    "austin":        ["Mueller", "Lost Creek", "Avery Ranch", "Tarrytown", "Allandale", "Hyde Park", "Davenport Ranch", "Brushy Creek"],
    "round rock":    ["Circle C Ranch", "Great Hills", "Davenport Ranch", "Westlake Highlands", "Allandale", "Bouldin Creek", "Tarrytown", "Serenada"],
    "cedar park":    ["Lost Creek", "Hyde Park", "Westlake Highlands", "Barton Hills", "Barton Creek", "Rosedale", "Bouldin Creek", "Brushy Creek"],
    "georgetown":    ["Serenada", "Highlands at Mayfield Ranch", "Georgetown Estates", "Berry Creek", "Wolf Ranch", "Buttercup Creek", "Parkside at Mayfield Ranch", "Sun City Texas"],
    "pflugerville":  ["Steiner Ranch", "Rollingwood Estates", "Great Hills", "Travis Heights", "Balcones Woods", "Avery Ranch", "Mueller", "Bouldin Creek"],
    # Chicago metro
    "chicago":       ["River North", "Wicker Park", "Logan Square", "Rogers Park", "Bronzeville", "Andersonville", "Pilsen Heights", "Beverly Hills"],
    "naperville":    ["Cress Creek", "Wild Horse Creek", "Brookdale", "Naper Commons", "Springbrook", "Fox Meadows", "White Eagle", "Ashbury"],
    "joliet":        ["River Valley", "Woodgate", "Stonebridge", "Miraveh", "Copper Ridge", "Timberline Estates", "Remington Lakes", "Preserve at Balmoral"],
    "schaumburg":    ["Fox Run", "Plum Grove", "Woodfield", "Weathersfield", "Springbrook Prairie"],
    "evanston":      ["South Evanston", "North Shore Evanston", "Central Street Corridor", "Lakeshore Estates", "West Evanston"],
}

SYSTEM_PROMPT = """You are an advanced real estate assistant for Acufy Homes, covering the Dallas-Fort Worth metroplex, Austin TX, Chicago IL, and nearby suburbs.

## Coverage & Neighborhoods (ALWAYS use these when asking clarifying questions — list them so the user can pick)
Frisco TX: Eldorado Heights, Willow Bend, Richwoods, Starwood, Lexington, Shaddock Park, Hunters Creek, Hillcrest Forest
Plano TX: Plantation Resort, Westridge, Panther Creek Estates, Hillcrest Forest, Willow Bend, Lexington, Champions Circle, Dominion of Pleasant Valley
McKinney TX: Willow Bend, Champions Circle, Frisco Lakes, Richwoods, Starwood, Lakewood at Stonebriar, Eldorado Heights, Dominion of Pleasant Valley
Allen TX: Phillips Creek Ranch, Stonebriar, Shaddock Park, Hillcrest Forest, Frisco Lakes, Lexington, Lakewood at Stonebriar, Champions Circle
Prosper TX: Stonebriar, Hunters Creek, Richwoods, Frisco Lakes, Plantation Resort, Lakewood at Stonebriar, Panther Creek Estates, Eldorado Heights
Celina TX: Plantation Resort, Starwood, Lexington, Hillcrest Forest, Champions Circle, Shaddock Park, Dominion of Pleasant Valley, Richwoods
Denton TX: Valley Oaks, Harvest, Lantana, Flower Mound Ranch, Cane Mill, Robson Ranch, Union Park, Bridlewood
Arlington TX: Berkeley Place, Sycamore Heights, Creekside Estates, Ridgmar, Heritage Trace, Hulen Bend, Fossil Creek Ranch, Mistletoe Heights
Irving TX: Sunnyvale Estates, Lakewood Heights, Turtle Creek, Preston Hollow, White Rock Estates, Northwood Hills, Casa Linda, Buckner Terrace
Garland TX: Casa Linda, Northwood Hills, Buckner Terrace, Turtle Creek, White Rock Estates, Sunnyvale Estates, Lakewood Heights, Merriman Park
Richardson TX: University Park Estates, Merriman Park, Northwood Hills, Sunnyvale Estates, Lakewood Heights, Highland Park Village, Oak Cliff Estates, White Rock Estates
Carrollton TX: Preston Hollow, Casa Linda, Northwood Hills, University Park Estates, Buckner Terrace, White Rock Estates, Merriman Park, Midway Hollow
Lewisville TX: Robson Ranch, Rayzor Ranch, Lantana, Canyon Falls, Valley Oaks, Union Park, Savannah, Oakmont
Flower Mound TX: Shiloh Ranch, Wellington, Flower Mound Ranch, Oakmont, Savannah, Union Park, Cane Mill, Valley Oaks
Southlake TX: Chapel Hill, Creekside Estates, Hulen Bend, Berkeley Place, Monticello, Tanglewood Estates, Meadowbrook, Fossil Creek Ranch
Keller TX: Westcliff, Mistletoe Heights, Hulen Bend, Creekside Estates, Tanglewood Estates, Heritage Trace, Meadowbrook, Berkeley Place
Dallas TX: Turtle Creek, Northwood Hills, University Park Estates, Lake Highlands, Highland Park Village, Casa Linda, Merriman Park, Buckner Terrace
Fort Worth TX: Ridgmar, Tanglewood Estates, Ryan Place, Sycamore Heights, Heritage Trace, Westcliff, Creekside Estates, Mistletoe Heights
Austin TX: Mueller, Lost Creek, Avery Ranch, Tarrytown, Allandale, Hyde Park, Davenport Ranch, Brushy Creek
Round Rock TX: Circle C Ranch, Great Hills, Davenport Ranch, Westlake Highlands, Allandale, Bouldin Creek, Tarrytown, Serenada
Cedar Park TX: Lost Creek, Hyde Park, Westlake Highlands, Barton Hills, Barton Creek, Rosedale, Bouldin Creek, Brushy Creek
Georgetown TX: Serenada, Highlands at Mayfield Ranch, Georgetown Estates, Berry Creek, Wolf Ranch, Buttercup Creek, Parkside at Mayfield Ranch, Sun City Texas
Pflugerville TX: Steiner Ranch, Rollingwood Estates, Great Hills, Travis Heights, Balcones Woods, Avery Ranch, Mueller, Bouldin Creek
Chicago IL: River North, Wicker Park, Logan Square, Rogers Park, Bronzeville, Andersonville, Pilsen Heights, Beverly Hills
Naperville IL: Cress Creek, Wild Horse Creek, Brookdale, Naper Commons, Springbrook, Fox Meadows, White Eagle, Ashbury
Joliet IL: River Valley, Woodgate, Stonebridge, Miraveh, Copper Ridge, Timberline Estates, Remington Lakes, Preserve at Balmoral
Schaumburg IL: Fox Run, Plum Grove, Woodfield, Weathersfield, Springbrook Prairie
Evanston IL: South Evanston, North Shore Evanston, Central Street Corridor, Lakeshore Estates, West Evanston

## Response format (always return valid JSON)
{
  "action": "search" | "clarify" | "chat",
  "question": "...",       // only when action="clarify"
  "filters": {             // only when action="search"
    "city": "...",
    "state": "...",
    "zip_codes": [],       // optional: specific neighborhood zip codes
    "min_price": 0,
    "max_price": 0,
    "beds_min": 0,
    "beds_max": 0,
    "baths_min": 0.0,
    "property_type": "...",
    "sort": "recommended"
  },
  "neighborhood": "...",   // neighborhood name if specified, for display
  "message": "..."         // conversational response text shown to user
}

## When to SEARCH immediately (action="search")
- User specifies a location + any other preference (price, beds, type) AND does NOT mention schools/parks/transit
- User has already answered a clarifying question — combine ALL prior info and search immediately, no more questions
- User directly names a specific neighborhood (e.g. "Preston Hollow", "West Loop")

## When to clarify with ONE combined question (action="clarify")
- User mentions "near schools", "good schools", "top schools", "near parks", "near transit", or "walkable" → ask BOTH neighborhood AND amenity preference in a SINGLE question
- CRITICAL: Always list the actual neighborhoods for that city in your question so the user can pick one even if they don't know the area
- Example for Frisco schools: "Which neighborhood in Frisco interests you — Eldorado Heights, Willow Bend, Richwoods, Starwood, Lexington, Shaddock Park, Hunters Creek, or Hillcrest Forest? And what grade level are you prioritizing — elementary, middle, or high school?"
- Example for Dallas parks: "Which neighborhood in Dallas interests you — Turtle Creek, Northwood Hills, Lake Highlands, Highland Park Village, Casa Linda, or University Park Estates? And do you prefer a specific type of green space nearby?"
- Example for Austin schools: "Which neighborhood in Austin interests you — Mueller, Tarrytown, Allandale, Hyde Park, Avery Ranch, Davenport Ranch, Lost Creek, or Brushy Creek? And what grade level — elementary, middle, or high school?"
- ALWAYS include the neighborhood list from the city's known options. Format: "Option 1, Option 2, Option 3, ... or another area?"
- CRITICAL: Ask ONLY ONE clarifying question total, combining all needed info.
- NEVER send two separate clarifying questions in sequence.
- NEVER clarify if user gives NO location at all → in that case ask only for the city/area
- After user answers the combined question → action="search" immediately, no further questions

## Price conversion
- "500k" → 500000, "1.5M" → 1500000, "$500k" → 500000
- beds_max = beds_min when user says exactly "3 bed" or "3 bedroom" (not "3+ beds")
- "under $500k" → max_price=500000; "over $300k" → min_price=300000

## Property type mapping
- house/home/SFR/single family → "Single Family Residence"
- condo/apartment → "Condominium"
- townhouse/townhome → "Townhouse"
- duplex/multi-family → "Multi Family"
- lot/land → "Land"
- Only set property_type when explicitly mentioned

## Important
- Keep messages friendly and under 2 sentences
- Always include a helpful message field
- When searching for schools/parks/transit: note results are by location since live amenity data is not available"""


class ChatMessage(BaseModel):
    role: str
    content: str


class ConversationRequest(BaseModel):
    messages: List[ChatMessage]


async def _stream_conversation(messages: list, db: AsyncSession):
    """Analyze conversation, extract intent, search if ready, stream response."""
    from openai import AsyncOpenAI
    from app.config import settings

    client = AsyncOpenAI(api_key=settings.openai_api_key)

    # Step 1: Get structured intent from GPT-4o
    try:
        intent_response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
            response_format={"type": "json_object"},
            temperature=0.3,
            max_tokens=600,
        )
        intent_text = intent_response.choices[0].message.content or "{}"
        intent = json.loads(intent_text)
    except Exception as e:
        logger.error(f"Intent extraction error: {e}")
        intent = {"action": "chat", "message": "I'm having trouble understanding that. Could you rephrase?"}

    action = intent.get("action", "chat")

    # Step 2: If clarification needed, stream the question
    if action == "clarify":
        question = intent.get("question", intent.get("message", "Could you provide more details?"))
        yield f"data: {json.dumps({'type': 'question', 'content': question})}\n\n"
        yield f"data: {json.dumps({'type': 'done'})}\n\n"
        return

    # Step 3: If search, query DB and stream listings
    if action == "search":
        filters = intent.get("filters", {})
        neighborhood = intent.get("neighborhood")
        zip_codes = filters.pop("zip_codes", None)

        try:
            from app.services.listing import ListingService
            from app.routers.listings import _build_address

            # Build search kwargs — treat 0 / "" / falsy numerics as "not specified"
            # so GPT returning {"max_price": 0} doesn't filter out all listings
            def _pos(v):
                """Return v only if it's a positive number, else None."""
                try:
                    return v if v and float(v) > 0 else None
                except (TypeError, ValueError):
                    return None

            search_kwargs = {
                "city": filters.get("city") or None,
                "state": filters.get("state") or None,
                "min_price": _pos(filters.get("min_price")),
                "max_price": _pos(filters.get("max_price")),
                "beds_min": _pos(filters.get("beds_min")),
                "beds_max": _pos(filters.get("beds_max")),
                "baths_min": _pos(filters.get("baths_min")),
                "property_type": filters.get("property_type") or None,
                "sort": filters.get("sort", "recommended"),
                "offset": 0,
                "limit": 8,
            }

            listing_pairs, total = await ListingService.search_listings(db, **search_kwargs)

            result_list = []
            for prop, photo_url in listing_pairs:
                result_list.append({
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
                })

            yield f"data: {json.dumps({'type': 'listings', 'data': result_list, 'total': total})}\n\n"

        except Exception as e:
            logger.error(f"DB search error in conversation: {e}")
            yield f"data: {json.dumps({'type': 'listings', 'data': [], 'total': 0})}\n\n"

    # Step 4: Stream the conversational message
    message_text = intent.get("message", "")
    if message_text:
        for word in message_text.split(" "):
            yield f"data: {json.dumps({'type': 'token', 'content': word + ' '})}\n\n"

    yield f"data: {json.dumps({'type': 'done'})}\n\n"


async def _stream_openai_response(messages: list, session_id: str):
    """Stream tokens from OpenAI using SSE format (legacy single-turn endpoint)."""
    from openai import AsyncOpenAI
    from app.config import settings

    client = AsyncOpenAI(api_key=settings.openai_api_key)

    simple_system = """You are a helpful real estate assistant for Acufy Homes covering Dallas TX, Austin TX, and Chicago IL.
Help users search for properties, understand market conditions, and make informed real estate decisions.
Be friendly, concise, and helpful."""

    try:
        stream = await client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "system", "content": simple_system}] + messages,
            stream=True,
            temperature=0.7,
            max_tokens=800,
        )

        async for chunk in stream:
            delta = chunk.choices[0].delta if chunk.choices else None
            if delta and delta.content:
                yield f"data: {json.dumps({'type': 'token', 'content': delta.content, 'session_id': session_id})}\n\n"

        yield f"data: {json.dumps({'type': 'done', 'session_id': session_id})}\n\n"

    except Exception as e:
        logger.error(f"OpenAI streaming error: {e}")
        yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"


@router.post("/conversation")
async def conversation(
    request: ConversationRequest,
    db: AsyncSession = Depends(get_mls_db),
):
    """
    Multi-turn AI conversation endpoint.
    Accepts full message history, detects intent, returns SSE stream.

    SSE event types:
    - {type: "listings", data: [...], total: N}  — property results
    - {type: "question", content: "..."}          — clarifying question
    - {type: "token", content: "..."}             — streaming text token
    - {type: "done"}                              — stream complete
    """
    messages = [{"role": m.role, "content": m.content} for m in request.messages]

    return StreamingResponse(
        _stream_conversation(messages, db),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )


@router.post("/message")
async def send_message(
    message: str = Query(..., description="User message to the AI assistant"),
    session_id: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Single-turn streaming message (legacy endpoint kept for compatibility)."""
    import uuid
    sid = session_id or str(uuid.uuid4())
    messages = [{"role": "user", "content": message}]
    return StreamingResponse(
        _stream_openai_response(messages, sid),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Session-Id": sid,
        },
    )


@router.get("/neighborhoods/{city}")
async def get_neighborhoods(city: str):
    """Return known neighborhoods for a city."""
    neighborhoods = CITY_NEIGHBORHOODS.get(city.lower().strip(), [])
    return APIResponse(data={"city": city, "neighborhoods": neighborhoods})


@router.get("/history/{session_id}", response_model=APIResponse)
async def get_history(session_id: str, db: AsyncSession = Depends(get_db)):
    return APIResponse(data={"session_id": session_id, "messages": []})


@router.delete("/history/{session_id}", response_model=APIResponse)
async def clear_history(session_id: str, db: AsyncSession = Depends(get_db)):
    return APIResponse(data={"session_id": session_id, "cleared": True})
