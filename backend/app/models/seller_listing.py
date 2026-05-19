"""Seller-submitted listing model stored in the app (writable) database."""
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class SellerListing(Base):
    __tablename__ = "seller_listings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Seller personal info
    seller_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    occupation: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    reason_for_selling: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Property details
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    city: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    year_built: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    beds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    baths: Mapped[Optional[float]] = mapped_column(Numeric(4, 1), nullable=True)
    sqft: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    has_pool: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Pricing
    price_per_sqft: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    total_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)

    # Photos — list of relative paths under /static/seller_images/
    photo_paths: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)

    # Workflow status: pending → active → rejected
    status: Mapped[str] = mapped_column(String(50), default="active", nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
