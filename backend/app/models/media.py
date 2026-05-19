from sqlalchemy import Column, Integer, String, Numeric, DateTime, Boolean, func
from sqlalchemy.dialects.postgresql import JSONB

from app.database import MLSBase


class Media(MLSBase):
    __tablename__ = "media"

    id = Column(Integer, primary_key=True)
    mls_id = Column(Integer, nullable=False)

    # Reference to property (via mls_id, not FK — actual DB has no property_id column)
    resource_record_id = Column(String, nullable=True)
    resource_record_key = Column(String, nullable=True)
    resource_name = Column(String, nullable=True)

    # Media details
    media_type = Column(String, nullable=True)  # "Photo", "Video", "Document"
    media_category = Column(String, nullable=True)  # "Exterior", "Interior", "MLS Form"
    media_url = Column(String(8000), nullable=True)  # Photo/video URL
    media_html = Column(String, nullable=True)

    # Metadata
    short_description = Column(String, nullable=True)
    long_description = Column(String, nullable=True)
    image_width = Column(Numeric, nullable=True)
    image_height = Column(Numeric, nullable=True)
    image_size_description = Column(String, nullable=True)

    # Order and status
    order = Column(Numeric, nullable=True)
    media_status = Column(String, nullable=True)
    media_modification_timestamp = Column(DateTime(timezone=True), nullable=True)
    preferred_photo_yn = Column(Boolean, nullable=True)

    # Audit
    modification_timestamp = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=True)

    def __repr__(self) -> str:
        return f"<Media(id={self.id}, type='{self.media_type}', url='{self.media_url[:50]}...')>"
