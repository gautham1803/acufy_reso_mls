from sqlalchemy import Column, Integer, BigInteger, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class UserActivity(Base):
    __tablename__ = "user_activity"

    id = Column(BigInteger, primary_key=True)

    # User reference
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    session_id = Column(String(36), nullable=False, index=True)  # UUID

    # Activity type
    event_type = Column(String(50), nullable=False)  # "listing_view", "favourite_add", "search", etc.

    # Context
    listing_id = Column(Integer, nullable=True, index=True)  # FK to property table
    event_metadata = Column(JSONB, nullable=True)  # Additional event data

    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    # Relationships
    user = relationship("User", back_populates="activities")

    def __repr__(self) -> str:
        return f"<UserActivity(id={self.id}, event_type='{self.event_type}', user_id={self.user_id})>"
