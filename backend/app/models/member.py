from sqlalchemy import Column, Integer, String, DateTime, Boolean, ARRAY, Numeric, func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.database import MLSBase


class Member(MLSBase):
    __tablename__ = "member"

    id = Column(Integer, primary_key=True)
    mls_id = Column(Integer, nullable=False)

    # Identity
    member_key = Column(String, nullable=True)
    member_mls_id = Column(String, nullable=True)
    member_login_id = Column(String, nullable=True)

    # Name
    member_first_name = Column(String, nullable=True)
    member_middle_name = Column(String, nullable=True)
    member_last_name = Column(String, nullable=True)
    member_full_name = Column(String, nullable=True)
    member_nickname = Column(String, nullable=True)
    member_name_prefix = Column(String, nullable=True)
    member_name_suffix = Column(String, nullable=True)

    # Contact
    member_email = Column(String, nullable=True)
    member_direct_phone = Column(String, nullable=True)
    member_mobile_phone = Column(String, nullable=True)
    member_office_phone = Column(String, nullable=True)
    member_office_phone_ext = Column(String, nullable=True)
    member_home_phone = Column(String, nullable=True)
    member_fax = Column(String, nullable=True)
    member_pager = Column(String, nullable=True)

    # Address
    member_address1 = Column(String, nullable=True)
    member_address2 = Column(String, nullable=True)
    member_city = Column(String, nullable=True)
    member_state_or_province = Column(String, nullable=True)
    member_postal_code = Column(String, nullable=True)
    member_country = Column(String, nullable=True)

    # Professional info
    member_bio = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    member_designation = Column(ARRAY(String), nullable=True)
    member_languages = Column(ARRAY(String), nullable=True)

    # Office and organization
    member_aor = Column(String, nullable=True)  # Area of Responsibility
    member_aor_mls_id = Column(String, nullable=True)

    # Membership
    member_mls_access_yn = Column(Boolean, nullable=True)
    member_mls_security_class = Column(String, nullable=True)
    member_national_association_id = Column(String, nullable=True)
    member_national_association_entry_date = Column(DateTime(timezone=True), nullable=True)

    # Media
    media = Column(JSONB, nullable=True)  # Photo URLs and metadata

    # Activity
    last_login_timestamp = Column(DateTime(timezone=True), nullable=True)

    # Audit
    modification_timestamp = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=True)

    # Relationships
    contact_listings = relationship("ContactListings", back_populates="member")

    def __repr__(self) -> str:
        return f"<Member(id={self.id}, name='{self.member_full_name}', email='{self.member_email}')>"
