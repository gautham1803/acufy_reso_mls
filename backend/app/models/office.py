from sqlalchemy import Column, Integer, String, DateTime, Boolean, func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.database import MLSBase


class Office(MLSBase):
    __tablename__ = "office"

    id = Column(Integer, primary_key=True)
    mls_id = Column(Integer, nullable=False)

    # Identity
    office_key = Column(String, nullable=True)
    office_mls_id = Column(String, nullable=True)

    # Basic info
    office_name = Column(String, nullable=True)
    office_address1 = Column(String, nullable=True)
    office_address2 = Column(String, nullable=True)
    office_city = Column(String, nullable=True)
    office_state_or_province = Column(String, nullable=True)
    office_postal_code = Column(String, nullable=True)
    office_country = Column(String, nullable=True)

    # Contact
    office_phone = Column(String, nullable=True)
    office_fax = Column(String, nullable=True)
    office_email = Column(String, nullable=True)
    office_website = Column(String, nullable=True)

    # Company info
    managing_broker_key = Column(String, nullable=True)
    principal_broker_key = Column(String, nullable=True)

    # Status
    office_status = Column(String, nullable=True)

    # Audit
    modification_timestamp = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=True)

    def __repr__(self) -> str:
        return f"<Office(id={self.id}, name='{self.office_name}', city='{self.office_city}')>"
