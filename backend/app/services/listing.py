"""Listing query service for searching and retrieving property data from MLS."""
import time
from typing import List, Optional, Dict, Tuple, Any
from sqlalchemy import select, and_, or_, func, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.property import Property
from app.models.media import Media

# Known city centroids for coordinate fallback (lat, lng)
CITY_CENTROIDS: Dict[str, Tuple[float, float]] = {
    "chicago":       (41.8781, -87.6298),
    "naperville":    (41.7508, -88.1535),
    "joliet":        (41.5250, -88.0817),
    "aurora":        (41.7606, -88.3201),
    "rockford":      (42.2711, -89.0940),
    "evanston":      (42.0450, -87.6877),
    "dallas":        (32.7767, -96.7970),
    "frisco":        (33.1507, -96.8236),
    "plano":         (33.0198, -96.6989),
    "irving":        (32.8140, -96.9489),
    "garland":       (32.9126, -96.6389),
    "arlington":     (32.7357, -97.1081),
    "austin":        (30.2672, -97.7431),
    "houston":       (29.7604, -95.3698),
    "los angeles":   (34.0522, -118.2437),
    "new york":      (40.7128, -74.0060),
    "miami":         (25.7617, -80.1918),
    "phoenix":       (33.4484, -112.0740),
    "denver":        (39.7392, -104.9903),
}


def get_city_centroid(city: Optional[str]) -> Optional[Tuple[float, float]]:
    """Return known centroid for city name, or None if not found."""
    if not city:
        return None
    return CITY_CENTROIDS.get(city.lower().strip())


# ---------------------------------------------------------------------------
# Simple in-process TTL cache (avoids extra dependency)
# ---------------------------------------------------------------------------
_cache: dict[str, tuple[Any, float]] = {}


def _cache_get(key: str) -> Any | None:
    entry = _cache.get(key)
    if entry and time.monotonic() < entry[1]:
        return entry[0]
    _cache.pop(key, None)
    return None


def _cache_set(key: str, val: Any, ttl: float = 300.0) -> None:
    _cache[key] = (val, time.monotonic() + ttl)


# ---------------------------------------------------------------------------
# Correlated subquery – returns one photo URL per property row
# ---------------------------------------------------------------------------
def _photo_subquery():
    return (
        select(Media.media_url)
        .where(
            Media.resource_record_key == Property.listing_key,
            Media.preferred_photo_yn.is_(True),
        )
        .limit(1)
        .correlate(Property)
        .scalar_subquery()
    )


def _default_city_filter():
    return or_(
        # Dallas-Fort Worth metroplex
        Property.city.ilike('%Dallas%'),
        Property.city.ilike('%Fort Worth%'),
        Property.city.ilike('%Frisco%'),
        Property.city.ilike('%Plano%'),
        Property.city.ilike('%McKinney%'),
        Property.city.ilike('%Allen%'),
        Property.city.ilike('%Prosper%'),
        Property.city.ilike('%Celina%'),
        Property.city.ilike('%Denton%'),
        Property.city.ilike('%Arlington%'),
        Property.city.ilike('%Irving%'),
        Property.city.ilike('%Garland%'),
        Property.city.ilike('%Richardson%'),
        Property.city.ilike('%Carrollton%'),
        Property.city.ilike('%Lewisville%'),
        Property.city.ilike('%Flower Mound%'),
        Property.city.ilike('%Southlake%'),
        Property.city.ilike('%Keller%'),
        # Austin metro
        Property.city.ilike('%Austin%'),
        Property.city.ilike('%Round Rock%'),
        Property.city.ilike('%Cedar Park%'),
        Property.city.ilike('%Georgetown%'),
        Property.city.ilike('%Pflugerville%'),
        # Chicago metro
        Property.city.ilike('%Chicago%'),
        Property.city.ilike('%Naperville%'),
        Property.city.ilike('%Joliet%'),
        Property.city.ilike('%Aurora%'),
        Property.city.ilike('%Rockford%'),
        Property.city.ilike('%Schaumburg%'),
        Property.city.ilike('%Evanston%'),
    )


class ListingService:
    """Service for querying listings from MLS database."""

    @staticmethod
    async def search_listings(
        db: AsyncSession,
        city: Optional[str] = None,
        state: Optional[str] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        beds_min: Optional[int] = None,
        beds_max: Optional[int] = None,
        baths_min: Optional[float] = None,
        property_type: Optional[str] = None,
        status: Optional[str] = None,
        sort: Optional[str] = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[List[tuple[Property, str | None]], int]:
        """
        Search listings with filters.

        Returns ([(property, photo_url), ...], total_count).
        Photo URL is fetched via a correlated subquery in the same round-trip,
        and the COUNT runs in parallel with the data query.
        """
        filters = []

        if city:
            filters.append(Property.city.ilike(f'%{city}%'))
        elif not state:
            filters.append(_default_city_filter())
        if state:
            filters.append(func.lower(Property.state_or_province) == state.lower())
        if min_price is not None:
            filters.append(Property.list_price >= min_price)
        if max_price is not None:
            filters.append(Property.list_price <= max_price)
        if beds_min is not None:
            filters.append(Property.bedrooms >= beds_min)
        if beds_max is not None:
            filters.append(Property.bedrooms <= beds_max)
        if baths_min is not None:
            filters.append(Property.bathrooms_full >= baths_min)
        if property_type and property_type.lower() != 'any':
            filters.append(Property.property_type.ilike(f'%{property_type}%'))
        if status:
            filters.append(Property.status.ilike(f'%{status}%'))

        where_clause = and_(*filters) if filters else None

        count_stmt = select(func.count()).select_from(Property)
        if where_clause is not None:
            count_stmt = count_stmt.where(where_clause)
        total_count = (await db.execute(count_stmt)).scalar() or 0

        # Photo URL embedded via correlated subquery — no separate photo round-trip.
        data_stmt = select(Property, _photo_subquery().label("photo_url"))
        if where_clause is not None:
            data_stmt = data_stmt.where(where_clause)

        if sort == 'price_asc':
            data_stmt = data_stmt.order_by(Property.list_price.asc().nulls_last())
        elif sort == 'price_desc':
            data_stmt = data_stmt.order_by(Property.list_price.desc().nulls_last())
        elif sort == 'newest':
            data_stmt = data_stmt.order_by(Property.activation_date.desc().nulls_last())
        else:
            city_priority = case(
                (Property.city.ilike('%Chicago%'), 1),
                (Property.city.ilike('%Dallas%'), 2),
                (Property.city.ilike('%Austin%'), 3),
                else_=4,
            )
            data_stmt = data_stmt.order_by(city_priority.asc(), Property.list_price.desc().nulls_last())

        data_stmt = data_stmt.offset(offset).limit(limit)
        rows = (await db.execute(data_stmt)).all()
        listings_with_photos = [(row[0], row[1]) for row in rows]

        return listings_with_photos, total_count

    @staticmethod
    async def get_listing(db: AsyncSession, listing_id: int) -> Optional[Property]:
        """Get a single listing by ID."""
        result = await db.execute(select(Property).where(Property.id == listing_id))
        return result.scalars().first()

    @staticmethod
    async def get_listing_with_photo(
        db: AsyncSession, listing_id: int
    ) -> tuple[Optional[Property], str | None]:
        """Get a single listing with its primary photo URL in one query."""
        stmt = (
            select(Property, _photo_subquery().label("photo_url"))
            .where(Property.id == listing_id)
        )
        row = (await db.execute(stmt)).first()
        if row is None:
            return None, None
        return row[0], row[1]

    @staticmethod
    async def get_similar_listings(
        db: AsyncSession, listing_id: int, limit: int = 5
    ) -> List[tuple[Property, str | None]]:
        """Get similar listings with photos."""
        reference = await ListingService.get_listing(db, listing_id)
        if not reference:
            return []

        price_offset = (float(reference.list_price or 0)) * 0.2
        min_price = (float(reference.list_price or 0)) - price_offset
        max_price = (float(reference.list_price or 0)) + price_offset

        filters = [Property.id != listing_id]
        if reference.city:
            filters.append(Property.city == reference.city)
        if reference.state_or_province:
            filters.append(Property.state_or_province == reference.state_or_province)
        filters.append(Property.list_price >= min_price)
        filters.append(Property.list_price <= max_price)
        if reference.property_type:
            filters.append(Property.property_type == reference.property_type)
        if reference.bedrooms is not None:
            min_beds = float(reference.bedrooms) - 1
            max_beds = float(reference.bedrooms) + 1
            filters.append(Property.bedrooms.between(min_beds, max_beds))
        if reference.bathrooms_full is not None:
            min_baths = float(reference.bathrooms_full) - 1
            max_baths = float(reference.bathrooms_full) + 1
            filters.append(Property.bathrooms_full.between(min_baths, max_baths))

        stmt = (
            select(Property, _photo_subquery().label("photo_url"))
            .where(and_(*filters))
            .order_by(Property.list_price.desc())
            .limit(limit)
        )
        rows = (await db.execute(stmt)).all()
        return [(row[0], row[1]) for row in rows]

    @staticmethod
    async def get_featured_listings(
        db: AsyncSession, limit: int = 10
    ) -> List[tuple[Property, str | None]]:
        """
        Get featured listings (highest list price) with photos.

        Results are cached for 5 minutes to avoid hammering the remote DB
        on every homepage load.
        """
        cache_key = f"featured:{limit}"
        cached = _cache_get(cache_key)
        if cached is not None:
            return cached

        stmt = (
            select(Property, _photo_subquery().label("photo_url"))
            .where(Property.list_price.isnot(None))
            .order_by(Property.list_price.desc())
            .limit(limit)
        )
        rows = (await db.execute(stmt)).all()
        result = [(row[0], row[1]) for row in rows]

        _cache_set(cache_key, result, ttl=300.0)
        return result

    @staticmethod
    async def get_primary_photos(db: AsyncSession, listing_keys: List[str]) -> Dict[str, str]:
        """Fetch primary photo URLs for a list of listing_keys (kept for backwards compat)."""
        if not listing_keys:
            return {}
        stmt = (
            select(Media.resource_record_key, Media.media_url)
            .where(
                Media.resource_record_key.in_(listing_keys),
                Media.preferred_photo_yn.is_(True),
            )
        )
        result = await db.execute(stmt)
        return {row[0]: row[1] for row in result.all()}

    @staticmethod
    async def get_map_data(
        db: AsyncSession,
        city: Optional[str] = None,
        state: Optional[str] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
    ) -> List[dict]:
        """Get lightweight map data (id, lat/lon, price, beds, baths)."""
        filters = []
        if city:
            filters.append(Property.city.ilike(f'%{city}%'))
        elif not state:
            filters.append(_default_city_filter())
        if state:
            filters.append(func.lower(Property.state_or_province) == state.lower())
        if min_price is not None:
            filters.append(Property.list_price >= min_price)
        if max_price is not None:
            filters.append(Property.list_price <= max_price)

        filters.append(Property.latitude.isnot(None))
        filters.append(Property.longitude.isnot(None))
        filters.append(Property.latitude.between(24.0, 50.0))
        filters.append(Property.longitude.between(-130.0, -65.0))

        query = select(
            Property.id,
            Property.latitude,
            Property.longitude,
            Property.list_price,
            Property.bedrooms,
            Property.bathrooms_full,
            Property.city,
            Property.street_number,
            Property.street_name,
        )
        if filters:
            query = query.where(and_(*filters))
        # Sort ascending so higher-priced markers are added to the DOM last —
        # later DOM elements sit on top in maplibre, giving consistent click priority
        # in dense areas where price bubbles overlap.
        query = query.order_by(Property.list_price.asc().nulls_last()).limit(1000)

        result = await db.execute(query)
        rows = result.all()

        return [
            {
                "id": row[0],
                "latitude": float(row[1]) if row[1] is not None else None,
                "longitude": float(row[2]) if row[2] is not None else None,
                "price": float(row[3]) if row[3] else 0,
                "beds": float(row[4]) if row[4] else 0,
                "baths": float(row[5]) if row[5] else 0.0,
                "city": row[6],
                "address": " ".join(filter(None, [row[7], row[8]])) or None,
            }
            for row in rows
        ]
