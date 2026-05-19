"""Sell router — handles seller-submitted listing form and returns seller listing detail."""
import logging
import os
import uuid as _uuid
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.seller_listing import SellerListing
from app.schemas.common import APIResponse
from app.schemas.listing import ListingCard, ListingDetail

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/sell", tags=["sell"])

# Static image storage directory (mounted at /static in main.py)
_STATIC_DIR = Path(__file__).resolve().parent.parent.parent / "static" / "seller_images"


def _seller_to_card(sl: SellerListing) -> ListingCard:
    """Convert a SellerListing ORM row to a ListingCard schema."""
    photos: list = sl.photo_paths or []
    first_photo: Optional[str] = None
    if photos:
        first_photo = f"/static/seller_images/{photos[0]}"

    return ListingCard(
        id=-sl.id,          # negative ID signals "seller listing" to detail endpoint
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


def _seller_to_detail(sl: SellerListing) -> ListingDetail:
    photos: list = sl.photo_paths or []
    first_photo: Optional[str] = None
    if photos:
        first_photo = f"/static/seller_images/{photos[0]}"

    return ListingDetail(
        id=-sl.id,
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
            f"Reason for selling: {sl.reason_for_selling or 'not specified'}. "
            + ("Has pool. " if sl.has_pool else "")
            + (f"Price per sqft: ${float(sl.price_per_sqft):,.0f}." if sl.price_per_sqft else "")
        ),
        latitude=0.0,
        longitude=0.0,
        image_url=first_photo,
        source="seller",
    )


@router.post("/submit")
async def submit_listing(
    name: str = Form(...),
    occupation: str = Form(""),
    reason: str = Form(""),
    address: str = Form(...),
    city: str = Form(""),
    state: str = Form(""),
    year_built: str = Form(""),
    beds: str = Form(""),
    baths: str = Form(""),
    sqft: str = Form(""),
    has_pool: str = Form("false"),
    price_per_sqft: str = Form(""),
    total_price: str = Form(""),
    images: List[UploadFile] = File(default=[]),
    db: AsyncSession = Depends(get_db),
):
    """Accept seller listing form submission, save images, persist to DB."""
    # Save uploaded images
    saved_paths: List[str] = []
    if images:
        _STATIC_DIR.mkdir(parents=True, exist_ok=True)
        listing_uuid = str(_uuid.uuid4())
        subdir = _STATIC_DIR / listing_uuid
        subdir.mkdir(parents=True, exist_ok=True)
        for img in images:
            if img.filename:
                # Sanitise filename
                safe_name = Path(img.filename).name
                dest = subdir / safe_name
                content = await img.read()
                dest.write_bytes(content)
                saved_paths.append(f"{listing_uuid}/{safe_name}")

    sl = SellerListing(
        seller_name=name,
        occupation=occupation or None,
        reason_for_selling=reason or None,
        address=address,
        city=city or None,
        state=state.upper() if state else None,
        year_built=int(year_built) if year_built.strip() else None,
        beds=int(beds) if beds.strip() else None,
        baths=float(baths) if baths.strip() else None,
        sqft=int(sqft) if sqft.strip() else None,
        has_pool=(has_pool.lower() == "true"),
        price_per_sqft=float(price_per_sqft) if price_per_sqft.strip() else None,
        total_price=float(total_price) if total_price.strip() else None,
        photo_paths=saved_paths if saved_paths else None,
        status="active",
    )
    db.add(sl)
    await db.commit()
    await db.refresh(sl)

    logger.info(f"Seller listing submitted: id={sl.id} address={sl.address}")

    # Fire CRM event so agents get notified of the new seller listing
    try:
        from app.services.crm_emitter import fire_lead_event
        fire_lead_event({
            "event_type": "post_for_sale",
            "name": name,
            "email": None,
            "phone": None,
            "listing_address": address,
            "listing_city": city or None,
            "listing_price": int(float(total_price)) if total_price.strip() else None,
        })
    except Exception:
        pass

    return {"id": sl.id, "status": "received", "message": "Your listing has been submitted successfully."}


@router.get("/listings", response_model=APIResponse[List[ListingCard]])
async def list_seller_listings(
    city: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Return all active seller-submitted listings (admin / merge helper)."""
    stmt = select(SellerListing).where(SellerListing.status == "active")
    if city:
        stmt = stmt.where(SellerListing.city.ilike(f"%{city}%"))
    stmt = stmt.order_by(SellerListing.created_at.desc())
    rows = (await db.execute(stmt)).scalars().all()
    return APIResponse(data=[_seller_to_card(sl) for sl in rows])


class AgentListingRequest(BaseModel):
    name: str
    email: str | None = None
    phone: str | None = None
    address: str
    city: str | None = None
    state: str | None = None
    total_price: int | None = None
    beds: int | None = None
    baths: float | None = None
    sqft: int | None = None
    notes: str | None = None
    acufy_user_id: int | None = None


@router.post("/agent-request", status_code=201)
async def request_agent_listing(body: AgentListingRequest, db: AsyncSession = Depends(get_db)):
    """User requests an agent to help sell their property.
    Creates a SellerListing with status='agent_requested' and fires a HIGH-PRIORITY
    CRM lead event so the assigned agent is notified immediately.
    """
    sl = SellerListing(
        seller_name=body.name,
        address=body.address,
        city=body.city or None,
        state=(body.state or "").upper() or None,
        beds=body.beds,
        baths=body.baths,
        sqft=body.sqft,
        total_price=body.total_price,
        status="agent_requested",
    )
    db.add(sl)
    await db.commit()
    await db.refresh(sl)

    # Fire HIGH-PRIORITY CRM event
    try:
        from app.services.crm_emitter import fire_lead_event
        fire_lead_event({
            "event_type": "agent_listing_request",
            "acufy_user_id": body.acufy_user_id,
            "name": body.name,
            "email": body.email,
            "phone": body.phone,
            "listing_address": body.address,
            "listing_city": body.city,
            "listing_price": body.total_price,
        })
    except Exception:
        pass

    return {"id": sl.id, "status": "received",
            "message": "Your request has been sent to an agent. They'll be in touch shortly!"}


@router.get("/detail/{seller_id}", response_model=APIResponse[ListingDetail])
async def get_seller_listing_detail(
    seller_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Fetch detail for a seller-submitted listing by its positive DB id."""
    sl = (await db.execute(
        select(SellerListing).where(
            SellerListing.id == seller_id,
            SellerListing.status == "active",
        )
    )).scalar_one_or_none()
    if sl is None:
        raise HTTPException(status_code=404, detail="Seller listing not found")
    return APIResponse(data=_seller_to_detail(sl))
