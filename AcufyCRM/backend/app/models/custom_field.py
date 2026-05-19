"""CustomField definition model — schema extension for tenant entities."""
from __future__ import annotations

import enum

from sqlalchemy import Boolean, Enum as SAEnum, ForeignKey, String, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import TenantMixin


class CustomFieldEntityType(str, enum.Enum):
    account = "account"
    contact = "contact"
    deal = "deal"
    product = "product"


class CustomFieldType(str, enum.Enum):
    text = "text"
    number = "number"
    date = "date"
    boolean = "boolean"
    select = "select"
    multi_select = "multi_select"


class CustomField(Base, TenantMixin):
    __tablename__ = "custom_fields"

    entity_type: Mapped[CustomFieldEntityType] = mapped_column(
        SAEnum(CustomFieldEntityType, name="custom_field_entity_type", create_type=False),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    field_type: Mapped[CustomFieldType] = mapped_column(
        SAEnum(CustomFieldType, name="custom_field_type", create_type=False),
        nullable=False,
    )
    options: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # type: ignore[type-arg]
    is_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
