"""Tours API endpoints for scheduling property viewings."""
from datetime import datetime, date
from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, cast
from sqlalchemy.types import Date

from app.database import get_db
from app.models.tour_requests import TourRequests
from app.schemas.common import APIResponse

router = APIRouter(prefix="/api/v1/tours", tags=["tours"])


async def _resolve_listing(listing_id: int) -> tuple[str | None, str | None]:
    """Return (listing_address, listing_key) from MLS DB."""
    try:
        from app.database import get_mls_db
        from app.models.property import Property
        async for mls in get_mls_db():
            row = (await mls.execute(
                select(Property).where(Property.id == listing_id)
            )).scalar_one_or_none()
            if not row:
                return None, None
            addr = getattr(row, "unparsed_address", None)
            if not addr:
                parts = [
                    getattr(row, "street_number", None),
                    getattr(row, "street_name", None),
                    getattr(row, "city", None),
                ]
                addr = " ".join(p for p in parts if p)
            city = getattr(row, "city", None) or ""
            state = getattr(row, "state_or_province", None) or ""
            full = ", ".join(p for p in [addr, city, state] if p)
            return full or None, getattr(row, "listing_key", None)
    except Exception:
        pass
    return None, None


@router.post("/", response_model=APIResponse)
async def create_tour_request(
    listing_id: int = Query(...),
    user_id: Optional[int] = Query(None),
    preferred_date: Optional[str] = Query(None, description="ISO date string YYYY-MM-DD"),
    preferred_time: Optional[str] = Query(None, description="Time slot e.g. '9:00 AM – 11:00 AM'"),
    tour_type: Optional[str] = Query(None, description="virtual | in-person"),
    contact_name: Optional[str] = Query(None),
    contact_email: Optional[str] = Query(None),
    contact_phone: Optional[str] = Query(None),
    notes: Optional[str] = Query(None),
    budget_min: Optional[int] = Query(None),
    budget_max: Optional[int] = Query(None),
    timeline_months: Optional[int] = Query(None),
    property_type_preference: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a tour request for a listing.

    Constraints:
      - A user cannot book two tours on the same calendar date (across any listing).
      - The requesting user is immediately registered as a CRM lead.
    """
    # Treat user_id=0 as anonymous (no FK to users table for guest requests)
    effective_user_id = user_id if user_id else None

    # ── Parse preferred date ──────────────────────────────────────────────────
    preferred_dt: datetime | None = None
    tour_date: date | None = None
    if preferred_date:
        try:
            preferred_dt = datetime.fromisoformat(preferred_date)
            tour_date = preferred_dt.date()
        except ValueError:
            pass

    # ── Same-day conflict check (by user_id OR email) ─────────────────────────
    if tour_date and (effective_user_id or contact_email):
        conflict_filters = []
        if effective_user_id:
            conflict_filters.append(TourRequests.user_id == effective_user_id)
        if contact_email:
            conflict_filters.append(TourRequests.visitor_email == contact_email)
        conflict_q = select(TourRequests).where(
            TourRequests.status.in_(["pending", "confirmed"]),
            cast(TourRequests.preferred_date, Date) == tour_date,
        )
        if len(conflict_filters) == 1:
            conflict_q = conflict_q.where(conflict_filters[0])
        else:
            from sqlalchemy import or_ as sa_or
            conflict_q = conflict_q.where(sa_or(*conflict_filters))
        conflict = (await db.execute(conflict_q)).scalars().first()
        if conflict:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"You already have a tour scheduled on {tour_date.strftime('%B %d, %Y')}. "
                    "Please choose a different date."
                ),
            )

    # ── Resolve listing address from MLS DB ───────────────────────────────────
    listing_address, listing_key = await _resolve_listing(listing_id)

    # ── Save tour request ─────────────────────────────────────────────────────
    tour = TourRequests(
        user_id=effective_user_id,
        listing_id=listing_id,
        status="pending",
        preferred_date=preferred_dt,
        preferred_time=preferred_time,
        notes=notes or "",
        visitor_email=contact_email,
        visitor_phone=contact_phone,
        budget_min=budget_min,
        budget_max=budget_max,
        timeline_months=timeline_months,
        property_type_preference=property_type_preference,
    )
    db.add(tour)
    await db.commit()
    await db.refresh(tour)

    # ── Emit lead event to CRM for every tour (guest or logged-in) ───────────
    if contact_email or contact_name or effective_user_id:
        from app.services.crm_emitter import fire_lead_event
        fire_lead_event({
            "acufy_user_id": effective_user_id,
            "event_type": "tour_request",
            "tour_type": tour_type or "in-person",
            "listing_id": listing_id,
            "listing_key": listing_key,
            "listing_address": listing_address,
            "preferred_date": preferred_date,
            "preferred_time": preferred_time,
            "email": contact_email,
            "phone": contact_phone,
            "name": contact_name,
            "budget_min": budget_min,
            "budget_max": budget_max,
            "timeline_months": timeline_months,
            "property_type_preference": property_type_preference,
        })

    return APIResponse(
        data={
            "id": tour.id,
            "listing_id": tour.listing_id,
            "status": tour.status,
            "preferred_date": preferred_date,
            "preferred_time": preferred_time,
            "listing_address": listing_address,
            "message": "Tour request submitted. You'll receive a confirmation email shortly.",
        }
    )


@router.get("/{tour_id}", response_model=APIResponse)
async def get_tour_request(tour_id: int, db: AsyncSession = Depends(get_db)):
    """Get tour request status and details."""
    try:
        tour = (await db.execute(
            select(TourRequests).where(TourRequests.id == tour_id)
        )).scalars().first()

        if not tour:
            return APIResponse(data={"error": "Tour request not found"})

        return APIResponse(
            data={
                "id": tour.id,
                "listing_id": tour.listing_id,
                "user_id": tour.user_id,
                "status": tour.status,
                "preferred_date": str(tour.preferred_date) if tour.preferred_date else None,
                "preferred_time": tour.preferred_time,
                "notes": tour.notes,
                "created_at": str(tour.created_at) if tour.created_at else None,
            }
        )
    except Exception as e:
        return APIResponse(data={"error": str(e)})


@router.get("/user/{user_id}", response_model=APIResponse)
async def get_user_tours(user_id: int, db: AsyncSession = Depends(get_db)):
    """Get all tour requests for a specific user."""
    try:
        tours = (await db.execute(
            select(TourRequests)
            .where(TourRequests.user_id == user_id)
            .order_by(TourRequests.preferred_date.desc())
        )).scalars().all()

        return APIResponse(
            data=[{
                "id": t.id,
                "listing_id": t.listing_id,
                "status": t.status,
                "preferred_date": str(t.preferred_date) if t.preferred_date else None,
                "preferred_time": t.preferred_time,
                "created_at": str(t.created_at),
            } for t in tours]
        )
    except Exception as e:
        return APIResponse(data={"error": str(e)})


@router.patch("/{tour_id}/status", response_model=APIResponse)
async def update_tour_status(
    tour_id: int,
    status: str = Query(..., description="pending, confirmed, cancelled"),
    db: AsyncSession = Depends(get_db),
):
    """Update tour request status (for agent use)."""
    if status not in ("pending", "confirmed", "cancelled"):
        return APIResponse(data={"error": "Invalid status. Use: pending, confirmed, cancelled"})

    try:
        tour = (await db.execute(
            select(TourRequests).where(TourRequests.id == tour_id)
        )).scalars().first()

        if not tour:
            return APIResponse(data={"error": "Tour request not found"})

        tour.status = status
        await db.commit()

        return APIResponse(data={"id": tour_id, "status": status, "updated": True})
    except Exception as e:
        return APIResponse(data={"error": str(e)})
