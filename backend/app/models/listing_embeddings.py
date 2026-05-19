from sqlalchemy import Column, Integer, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class ListingEmbeddings(Base):
    __tablename__ = "listing_embeddings"

    listing_id = Column(Integer, primary_key=True)

    # OpenAI text-embedding-3-small: 1536 dimensions (stored as JSONB array)
    embedding = Column(JSONB, nullable=True)

    # Timestamp
    embedded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self) -> str:
        return f"<ListingEmbeddings(listing_id={self.listing_id}, embedded_at='{self.embedded_at}')>"
