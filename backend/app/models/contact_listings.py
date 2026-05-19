from sqlalchemy import Column, Integer, BigInteger, String, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.database import MLSBase


class ContactListings(MLSBase):
    __tablename__ = "contact_listings"

    id = Column(Integer, primary_key=True)
    mls_id = Column(Integer, nullable=False)

    # Foreign keys (references)
    contact = Column(BigInteger, ForeignKey("member.id"), nullable=True)  # agent ID
    contact_key = Column(String, nullable=True)
    contact_login_id = Column(String, nullable=True)

    listing = Column(Integer, ForeignKey("property.id"), nullable=True)  # property ID
    listing_id = Column(String, nullable=True)
    listing_key = Column(String, nullable=True)

    # Relationship details
    contact_listing_preference = Column(String, nullable=True)  # "ListingAgent", "SellingAgent", etc.
    class_name = Column(String, nullable=True)

    # Notes
    listing_notes = Column(JSONB, nullable=True)
    last_agent_note_timestamp = Column(DateTime(timezone=True), nullable=True)
    last_contact_note_timestamp = Column(DateTime(timezone=True), nullable=True)

    # Interaction tracking
    listing_viewed_yn = Column(Boolean, nullable=True)
    portal_last_visited_timestamp = Column(DateTime(timezone=True), nullable=True)
    direct_email_yn = Column(Boolean, nullable=True)

    # Audit
    contact_listings_key = Column(String, nullable=True)
    listing_sent_timestamp = Column(DateTime(timezone=True), nullable=True)
    listing_modification_timestamp = Column(DateTime(timezone=True), nullable=True)
    modification_timestamp = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=True)

    # Relationships
    member = relationship("Member", back_populates="contact_listings")

    def __repr__(self) -> str:
        return f"<ContactListings(id={self.id}, contact={self.contact}, listing={self.listing})>"
