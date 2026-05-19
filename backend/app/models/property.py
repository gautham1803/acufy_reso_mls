from sqlalchemy import Column, Integer, String, Numeric, DateTime, Boolean, ForeignKey, Text, ARRAY, func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSON, JSONB

from app.database import MLSBase


class Property(MLSBase):
    """Read-only property/listing model from MLS database."""
    __tablename__ = "property"

    id = Column(Integer, primary_key=True)
    mls_id = Column(Integer, nullable=False)
    listing_key = Column(String, nullable=True)  # UUID linking to media.resource_record_key

    # Address fields
    unparsed_address = Column(String, nullable=True)
    street_number = Column(String, nullable=True)
    street_name = Column(String, nullable=True)
    street_suffix = Column(String, nullable=True)
    street_dir_prefix = Column(String, nullable=True)
    unit_number = Column(String, nullable=True)
    city = Column(String, nullable=True)
    state_or_province = Column(String, nullable=True)
    postal_code = Column(String, nullable=True)
    country = Column(String, nullable=True)

    # Coordinates
    latitude = Column(Numeric(precision=10, scale=8), nullable=True)
    longitude = Column(Numeric(precision=11, scale=8), nullable=True)

    # Property details
    property_type = Column(String, nullable=True)
    bedrooms = Column('bedrooms_total', Numeric, nullable=True)
    bathrooms_full = Column(Numeric, nullable=True)
    bathrooms_half = Column(Numeric, nullable=True)
    bathrooms_total = Column('bathrooms_total_integer', Numeric, nullable=True)

    # Area/size
    living_area = Column(Numeric, nullable=True)
    above_grade_finished_area = Column(Numeric, nullable=True)
    lot_size_area = Column('lot_size_square_feet', Numeric, nullable=True)

    # Property features
    year_built = Column(Integer, nullable=True)
    architectural_style = Column(ARRAY(String), nullable=True)
    accessibility_features = Column(ARRAY(String), nullable=True)
    appliances = Column(ARRAY(String), nullable=True)

    # Listing information
    list_price = Column(Numeric, nullable=True)
    status = Column('standard_status', String, nullable=True)
    class_or_category = Column('property_sub_type', String, nullable=True)
    public_remarks = Column(Text, nullable=True)
    private_remarks = Column(Text, nullable=True)

    # Media and URLs
    virtual_tour_url = Column('virtual_tour_url_branded', String, nullable=True)

    # Association/HOA
    association_yn = Column(Boolean, nullable=True)
    association_fee = Column(Numeric, nullable=True)
    association_name = Column(String, nullable=True)

    # Dates
    activation_date = Column(DateTime(timezone=True), nullable=True)
    expiration_date = Column(DateTime(timezone=True), nullable=True)
    close_date = Column(DateTime(timezone=True), nullable=True)
    modification_timestamp = Column(DateTime(timezone=True), nullable=True)
    original_entry_timestamp = Column(DateTime(timezone=True), nullable=True)

    # Audit
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=True)

    # JSON fields for extended data
    history_transactional = Column(JSONB, nullable=True)

    def __repr__(self) -> str:
        return f"<Property(id={self.id}, address='{self.unparsed_address}', city='{self.city}')>"
