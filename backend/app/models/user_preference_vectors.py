from sqlalchemy import Column, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class UserPreferenceVectors(Base):
    __tablename__ = "user_preference_vectors"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)

    # Aggregated preference vector (1536 dimensions, same as listing embeddings)
    # Computed from user activity: favourites (weight 3x), views (2x), clicks (1x)
    # Stored as JSONB array
    preference_vector = Column(JSONB, nullable=True)

    # Metadata
    embedding_count = Column(Integer, default=0)  # How many events contributed
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="preference_vector")

    def __repr__(self) -> str:
        return f"<UserPreferenceVectors(user_id={self.user_id}, count={self.embedding_count})>"
