from sqlalchemy import Column, Integer, String, DateTime, Boolean, func
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)

    # Profile
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)

    # Preferences
    preferred_location = Column(String(255), nullable=True)  # City, state
    price_range_min = Column(Integer, nullable=True)
    price_range_max = Column(Integer, nullable=True)
    bedrooms_min = Column(Integer, nullable=True)
    preferred_property_types = Column(String, nullable=True)  # JSON array

    # Activity
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime(timezone=True), nullable=True)

    # Audit
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    activities = relationship("UserActivity", back_populates="user")
    saved_searches = relationship("SavedSearches", back_populates="user")
    tour_requests = relationship("TourRequests", back_populates="user")
    preference_vector = relationship("UserPreferenceVectors", back_populates="user", uselist=False)

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', username='{self.username}')>"
