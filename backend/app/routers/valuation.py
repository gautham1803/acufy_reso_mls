"""Valuation API endpoints — AVM price estimates."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_mls_db
from app.schemas.common import APIResponse

router = APIRouter(prefix="/api/v1/valuation", tags=["valuation"])


def _estimate_price(list_price: float, sqft: int, beds: int, baths: float) -> dict:
    """Simple AVM estimate: ±10% confidence band around list price."""
    if list_price <= 0:
        return {"estimate": 0, "low": 0, "high": 0, "confidence": "low"}
    low = int(list_price * 0.90)
    high = int(list_price * 1.10)
    return {
        "estimate": int(list_price),
        "low": low,
        "high": high,
        "price_per_sqft": round(list_price / sqft, 2) if sqft else None,
        "confidence": "medium",
    }


@router.get("/{listing_id}/estimate", response_model=APIResponse)
async def get_avm_estimate(
    listing_id: int,
    db: AsyncSession = Depends(get_mls_db),
):
    """
    Get AVM price estimate for a listing.
    Returns estimated value with confidence band (±10% of list price).
    """
    try:
        from app.services.listing import ListingService
        listing = await ListingService.get_listing(db, listing_id)

        if not listing:
            return APIResponse(data={"error": "Listing not found"})

        estimate = _estimate_price(
            float(listing.list_price or 0),
            int(listing.living_area or 0),
            int(listing.bedrooms or 0),
            float(listing.bathrooms_full or 0),
        )

        return APIResponse(
            data={
                "listing_id": listing_id,
                "address": listing.address_line_1 or "",
                "city": listing.city or "",
                "state": listing.state_or_province or "",
                **estimate,
            }
        )
    except Exception as e:
        return APIResponse(data={"error": str(e)})


@router.get("/custom", response_model=APIResponse)
async def estimate_custom(
    address: str = Query(..., description="Street address"),
    city: str = Query(...),
    state: str = Query(...),
    sqft: Optional[int] = Query(None),
    beds: Optional[int] = Query(None),
    baths: Optional[float] = Query(None),
    db: AsyncSession = Depends(get_mls_db),
):
    """
    Get AVM estimate for an address by finding comparable sales.
    Uses median price of recent comparable listings in the same city.
    """
    try:
        from sqlalchemy import select, func
        from app.models.property import Property

        from sqlalchemy import and_

        # Build comp filters — tighten progressively if beds/baths/sqft are provided
        base_filters = [
            Property.city.ilike(f"%{city}%"),
            Property.state_or_province.ilike(f"%{state}%"),
            Property.list_price.isnot(None),
            Property.list_price > 10000,
        ]
        tight_filters = list(base_filters)
        if beds:
            tight_filters.append(Property.bedrooms.between(beds - 1, beds + 1))
        if baths:
            tight_filters.append(Property.bathrooms_full.between(max(0, baths - 1), baths + 1))
        if sqft:
            tight_filters.append(Property.living_area.between(int(sqft * 0.7), int(sqft * 1.3)))

        # Try tight comps first; fall back to city-wide if too few
        for filter_set in [tight_filters, base_filters]:
            result = await db.execute(
                select(
                    func.avg(Property.list_price),
                    func.count(Property.id),
                    func.avg(Property.living_area),
                ).where(and_(*filter_set))
            )
            row = result.first()
            avg_price  = float(row[0]) if row and row[0] else 0
            comp_count = int(row[1]) if row and row[1] else 0
            avg_sqft   = float(row[2]) if row and row[2] else 0
            if comp_count >= 3:
                break

        if avg_price == 0:
            return APIResponse(data={
                "address": address, "city": city, "state": state,
                "estimate": None, "reason": "Insufficient comparable data",
            })

        # Adjust estimate using provided sqft vs average sqft of comps
        if sqft and avg_sqft and sqft != avg_sqft:
            ratio = sqft / avg_sqft
            avg_price = avg_price * (0.6 + 0.4 * ratio)  # partial size adjustment

        price_per_sqft = round(avg_price / sqft, 2) if sqft else None

        # Confidence band: tighter when more comps available
        band = 0.10 if comp_count >= 20 else 0.14 if comp_count >= 5 else 0.18

        return APIResponse(
            data={
                "address": address,
                "city": city,
                "state": state,
                "estimate": int(avg_price),
                "low":  int(avg_price * (1 - band)),
                "high": int(avg_price * (1 + band)),
                "price_per_sqft": price_per_sqft,
                "comps_used": comp_count,
                "confidence": "high" if comp_count >= 20 else "medium" if comp_count >= 5 else "low",
            }
        )
    except Exception as e:
        return APIResponse(data={"error": str(e)})
