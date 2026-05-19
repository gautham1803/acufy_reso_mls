from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class SavedSearches(Base):
    __tablename__ = "saved_searches"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Search metadata
    name = Column(String(255), nullable=False)
    description = Column(String(1000), nullable=True)

    # Serialized search filters
    filters = Column(JSONB, nullable=False)  # {city, state, min_price, max_price, beds, baths, etc.}
    search_type = Column(String(50), nullable=True)  # "buy", "rent", "sell"

    # Alerts
    alert_enabled = Column(Boolean, default=False)
    alert_frequency = Column(String(50), nullable=True)  # "daily", "weekly", "instant"

    # Audit
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="saved_searches")

    def __repr__(self) -> str:
        return f"<SavedSearches(id={self.id}, user_id={self.user_id}, name='{self.name}')>"
