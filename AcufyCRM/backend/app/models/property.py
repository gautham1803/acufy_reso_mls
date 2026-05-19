"""Property model — CRM-side cache of MLS listings linked to deals and leads."""
from __future__ import annotations

import enum
from decimal import Decimal
from uuid import UUID

from sqlalchemy import Enum as SAEnum, ForeignKey, Numeric, String, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import TenantMixin


class PropertyStatus(str, enum.Enum):
    active = "active"
    in_pipeline = "in_pipeline"
    sold = "sold"
    foreclosure = "foreclosure"


class Property(Base, TenantMixin):
    __tablename__ = "properties"

    listing_key: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    street_address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(50), nullable=True)
    zip_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    list_price: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    property_status: Mapped[PropertyStatus] = mapped_column(
        SAEnum(PropertyStatus, name="property_status", create_type=False),
        nullable=False,
        default=PropertyStatus.active,
    )
    assigned_agent_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    mls_data: Mapped[dict] = mapped_column(  # type: ignore[type-arg]
        JSONB, server_default=text("'{}'::jsonb"), nullable=False
    )
