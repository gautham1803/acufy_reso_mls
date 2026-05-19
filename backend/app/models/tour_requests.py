from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, func, Numeric
from sqlalchemy.orm import relationship

from app.database import Base


class TourRequests(Base):
    __tablename__ = "tour_requests"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    listing_id = Column(Integer, nullable=False, index=True)  # FK to property table

    # Tour details
    preferred_date = Column(DateTime(timezone=True), nullable=True)
    preferred_time = Column(String(50), nullable=True)  # "morning", "afternoon", "evening"
    tour_type = Column(String(50), nullable=True)  # "in-person", "virtual"
    notes = Column(Text, nullable=True)

    # Status
    status = Column(String(50), default="pending")  # "pending", "confirmed", "cancelled", "completed"

    # Contact info
    visitor_phone = Column(String(20), nullable=True)
    visitor_email = Column(String(255), nullable=True)

    # Lead qualification fields (sent to CRM)
    budget_min = Column(Integer, nullable=True)
    budget_max = Column(Integer, nullable=True)
    timeline_months = Column(Integer, nullable=True)
    property_type_preference = Column(String(100), nullable=True)

    # Audit
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    confirmed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", back_populates="tour_requests")

    def __repr__(self) -> str:
        return f"<TourRequests(id={self.id}, user_id={self.user_id}, listing_id={self.listing_id}, status='{self.status}')>"
