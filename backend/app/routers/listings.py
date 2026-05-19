"""Listings API endpoints."""
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

from app.database import get_mls_db, get_db
from app.schemas.common import APIResponse, APIMeta
from app.schemas.listing import (
    ListingDetail,
    ListingCard,
    MapListingPin,
    PriceHistoryEntry,
)
from app.services.listing import ListingService


def _is_in_lake_michigan(lat: float, lng: float) -> bool:
    """Return True if the coordinate falls in Lake Michigan.

    Covers the full lake (lat 41.4–46.2). Shore values on the Illinois/Wisconsin
    side are shifted ~0.010–0.015° inland to account for MapTiler tile rendering
    offset that makes land near the shoreline appear to be in the water.
    """
    if lat < 41.40 or lat > 46.20:
        return False
    if   lat >= 45.80: shore = -84.85   # Straits of Mackinac
    elif lat >= 45.00: shore = -87.10   # Upper Lake / Green Bay approach
    elif lat >= 44.00: shore = -87.60   # Door County WI
    elif lat >= 43.00: shore = -87.70   # Sheboygan / Milwaukee WI
    elif lat >= 42.50: shore = -87.77   # Kenosha / Racine WI
    elif lat >= 42.20: shore = -87.74   # Waukegan / Zion IL
    elif lat >= 42.05: shore = -87.725  # Wilmette / Winnetka IL
    elif lat >= 42.00: shore = -87.707  # Evanston north IL
    elif lat >= 41.95: shore = -87.687  # Rogers Park IL
    elif lat >= 41.92: shore = -87.672  # Edgewater / Uptown IL
    elif lat >= 41.88: shore = -87.637  # Lincoln Park / Loop IL
    elif lat >= 41.84: shore = -87.629  # Near South / Museum Campus IL
    elif lat >= 41.80: shore = -87.617  # Bronzeville IL
    elif lat >= 41.76: shore = -87.592  # Hyde Park IL
    elif lat >= 41.72: shore = -87.567  # South Shore IL
    elif lat >= 41.60: shore = -87.542  # Far South / Calumet IL
    else:              shore = -87.530  # Southern fringe (41.4–41.6)
    return lng > shore

_CITY_CENTROIDS: dict[str, tuple[float, float]] = {
    # Centroids placed well inland, away from rivers and lakefront
    "chicago":    (41.8500, -87.7500),  # Pilsen/Little Village — solid land
    "dallas":     (32.7767, -96.7970),
    "austin":     (30.2672, -97.7431),
    "naperville": (41.7508, -88.1535),
    "joliet":     (41.5250, -88.0817),
    "aurora":     (41.7606, -88.3201),
    "rockford":   (42.2711, -89.0940),
}

router = APIRouter(prefix="/api/v1/listings", tags=["listings"])


def _seller_card(sl) -> ListingCard:
    """Convert SellerListing ORM row → ListingCard with negative id & source='seller'."""
    from pathlib import Path as _Path
    photos = sl.photo_paths or []
    first_photo: Optional[str] = f"/static/seller_images/{photos[0]}" if photos else None
    return ListingCard(
        id=-sl.id,
        address=sl.address,
        city=sl.city or "",
        state=sl.state or "",
        price=int(sl.total_price) if sl.total_price else 0,
        beds=sl.beds or 0,
        baths=float(sl.baths) if sl.baths else 0.0,
        sqft=sl.sqft or 0,
        status="Active",
        property_type="Residential",
        image_url=first_photo,
        source="seller",
    )


def _build_address(listing) -> str:
    """Construct address string from street components."""
    if listing.unparsed_address:
        return listing.unparsed_address
    parts = []
    if listing.street_number:
        parts.append(listing.street_number)
    if getattr(listing, 'street_dir_prefix', None):
        parts.append(listing.street_dir_prefix)
    if listing.street_name:
        parts.append(listing.street_name)
    if getattr(listing, 'street_suffix', None):
        parts.append(listing.street_suffix)
    return " ".join(parts)


def _listing_to_card(listing, image_url: str | None) -> ListingCard:
    return ListingCard(
        id=listing.id,
        address=_build_address(listing),
        city=listing.city or "",
        state=listing.state_or_province or "",
        price=int(listing.list_price) if listing.list_price else 0,
        beds=int(listing.bedrooms) if listing.bedrooms else 0,
        baths=float(listing.bathrooms_full) if listing.bathrooms_full else 0.0,
        sqft=int(listing.living_area) if listing.living_area else 0,
        status=listing.status or "Unknown",
        property_type=listing.property_type or "Unknown",
        image_url=image_url,
    )


@router.get("/", response_model=APIResponse[List[ListingCard]])
async def list_listings(
    city: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    min_price: Optional[int] = Query(None),
    max_price: Optional[int] = Query(None),
    beds_min: Optional[int] = Query(None),
    beds_max: Optional[int] = Query(None),
    baths_min: Optional[float] = Query(None),
    property_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    sort: str = Query("recommended"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_mls_db),
    app_db: AsyncSession = Depends(get_db),
):
    """Paginated property search with filters.

    Results include both MLS listings (read-only) and seller-submitted listings
    (stored in the app DB). Seller listings appear first on page 1.
    """
    offset = (page - 1) * page_size

    # ── Seller listings (app DB) — only prepend on page 1 ──
    seller_cards: List[ListingCard] = []
    if page == 1:
        try:
            from app.models.seller_listing import SellerListing
            sel_stmt = select(SellerListing).where(SellerListing.status == "active")
            if city:
                sel_stmt = sel_stmt.where(SellerListing.city.ilike(f"%{city}%"))
            if state:
                from sqlalchemy import func as _func
                sel_stmt = sel_stmt.where(
                    _func.lower(SellerListing.state) == state.lower()
                )
            if min_price is not None:
                sel_stmt = sel_stmt.where(SellerListing.total_price >= min_price)
            if max_price is not None:
                sel_stmt = sel_stmt.where(SellerListing.total_price <= max_price)
            if beds_min is not None:
                sel_stmt = sel_stmt.where(SellerListing.beds >= beds_min)
            if baths_min is not None:
                sel_stmt = sel_stmt.where(SellerListing.baths >= baths_min)
            sel_stmt = sel_stmt.order_by(SellerListing.created_at.desc())
            seller_rows = (await app_db.execute(sel_stmt)).scalars().all()
            seller_cards = [_seller_card(sl) for sl in seller_rows]
        except Exception as e:
            logger.warning(f"Seller listings fetch failed (non-fatal): {e}")

    # ── MLS listings ──
    try:
        listing_pairs, total_count = await ListingService.search_listings(
            db, city=city, state=state, min_price=min_price, max_price=max_price,
            beds_min=beds_min, beds_max=beds_max, baths_min=baths_min,
            property_type=property_type, status=status, sort=sort, offset=offset, limit=page_size,
        )
        mls_cards = [_listing_to_card(l, url) for l, url in listing_pairs]
    except Exception as e:
        logger.error(f"Listings search error: {e}", exc_info=True)
        mls_cards = []
        total_count = 0

    combined = seller_cards + mls_cards
    return APIResponse(
        data=combined,
        meta=APIMeta(
            total_count=total_count + len(seller_cards),
            page=page,
            page_size=page_size,
        ),
    )


@router.get("/map", response_model=APIResponse[List[MapListingPin]])
async def get_listings_for_map(
    response: Response,
    city: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    min_price: Optional[int] = Query(None),
    max_price: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_mls_db),
):
    """Lightweight map endpoint returning id, lat, lng, price."""
    # Force browsers to never cache map pin responses so coordinate fixes apply immediately
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    try:
        map_data = await ListingService.get_map_data(
            db, city=city, state=state, min_price=min_price, max_price=max_price,
        )
        data = []
        for item in map_data:
            lat = item["latitude"]
            lng = item["longitude"]
            city_key = (item.get("city") or "").strip().lower()

            if (
                lat is None or lng is None
                or not (24.0 <= lat <= 50.0 and -130.0 <= lng <= -65.0)
                or _is_in_lake_michigan(lat, lng)
            ):
                continue

            data.append(MapListingPin(
                id=item["id"],
                latitude=lat,
                longitude=lng,
                price=int(item["price"]) if item["price"] else 0,
                beds=item["beds"],
                baths=item["baths"],
                city=item.get("city"),
                address=item.get("address"),
            ))
        return APIResponse(data=data)
    except Exception as e:
        logger.error(f"Map data error: {e}", exc_info=True)
        return APIResponse(data=[])


@router.get("/featured", response_model=APIResponse[List[ListingCard]])
async def get_featured_listings(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_mls_db),
):
    """Get featured properties (highest list price)."""
    try:
        featured_pairs = await ListingService.get_featured_listings(db, limit=limit)
        return APIResponse(data=[_listing_to_card(l, url) for l, url in featured_pairs])
    except Exception as e:
        logger.error(f"Featured listings error: {e}", exc_info=True)
        return APIResponse(data=[])


@router.get("/{listing_id}", response_model=APIResponse[ListingDetail])
async def get_listing(
    listing_id: int,
    db: AsyncSession = Depends(get_mls_db),
    app_db: AsyncSession = Depends(get_db),
):
    """Get single property detail.

    Negative listing_id values denote seller-submitted listings (stored in the app DB).
    Positive values are standard MLS listings.
    """
    # ── Seller listing (negative id) ──
    if listing_id < 0:
        try:
            from app.models.seller_listing import SellerListing
            seller_id = -listing_id
            sl = (await app_db.execute(
                select(SellerListing).where(
                    SellerListing.id == seller_id,
                    SellerListing.status == "active",
                )
            )).scalar_one_or_none()
            if sl is None:
                raise HTTPException(status_code=404, detail="Seller listing not found")
            photos = sl.photo_paths or []
            first_photo: Optional[str] = f"/static/seller_images/{photos[0]}" if photos else None
            return APIResponse(
                data=ListingDetail(
                    id=listing_id,
                    address=sl.address,
                    city=sl.city or "",
                    state=sl.state or "",
                    zip_code="",
                    price=int(sl.total_price) if sl.total_price else 0,
                    beds=sl.beds or 0,
                    baths=float(sl.baths) if sl.baths else 0.0,
                    sqft=sl.sqft or 0,
                    lot_sqft=0,
                    status="Active",
                    property_type="Residential",
                    year_built=sl.year_built or 0,
                    description=(
                        f"Owner-listed property in {sl.city or 'unknown city'}. "
                        f"Reason for selling: {sl.reason_for_selling or 'not specified'}."
                        + (" Has pool." if sl.has_pool else "")
                        + (f" Price per sqft: ${float(sl.price_per_sqft):,.0f}." if sl.price_per_sqft else "")
                    ),
                    latitude=0.0,
                    longitude=0.0,
                    image_url=first_photo,
                    source="seller",
                )
            )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # ── MLS listing (positive id) ──
    try:
        listing, image_url = await ListingService.get_listing_with_photo(db, listing_id)
        if not listing:
            raise HTTPException(status_code=404, detail="Property not found")

        return APIResponse(
            data=ListingDetail(
                id=listing.id,
                address=_build_address(listing),
                city=listing.city or "",
                state=listing.state_or_province or "",
                zip_code=listing.postal_code or "",
                price=int(listing.list_price) if listing.list_price else 0,
                beds=int(listing.bedrooms) if listing.bedrooms else 0,
                baths=float(listing.bathrooms_full) if listing.bathrooms_full else 0.0,
                sqft=int(listing.living_area) if listing.living_area else 0,
                lot_sqft=int(listing.lot_size_area) if listing.lot_size_area else 0,
                status=listing.status or "Unknown",
                property_type=listing.property_type or "Unknown",
                year_built=listing.year_built or 0,
                description=listing.public_remarks or "",
                latitude=float(listing.latitude) if listing.latitude else 0.0,
                longitude=float(listing.longitude) if listing.longitude else 0.0,
                image_url=image_url,
                source="mls",
            )
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{listing_id}/similar", response_model=APIResponse[List[ListingCard]])
async def get_similar_listings(
    listing_id: int,
    limit: int = Query(6, ge=1, le=20),
    db: AsyncSession = Depends(get_mls_db),
):
    """Get similar properties based on characteristics."""
    try:
        similar_pairs = await ListingService.get_similar_listings(db, listing_id, limit=limit)
        return APIResponse(data=[_listing_to_card(l, url) for l, url in similar_pairs])
    except Exception as e:
        logger.error(f"Similar listings error: {e}", exc_info=True)
        return APIResponse(data=[])


@router.get("/{listing_id}/price-history", response_model=APIResponse[List[PriceHistoryEntry]])
async def get_price_history(
    listing_id: int,
    db: AsyncSession = Depends(get_mls_db),
):
    """Get price history for a property."""
    try:
        listing = await ListingService.get_listing(db, listing_id)
        if not listing:
            raise HTTPException(status_code=404, detail="Property not found")

        return APIResponse(
            data=[
                PriceHistoryEntry(
                    date=str(listing.activation_date) if listing.activation_date else "",
                    price=int(listing.list_price) if listing.list_price else 0,
                    event="Listed",
                )
            ]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
