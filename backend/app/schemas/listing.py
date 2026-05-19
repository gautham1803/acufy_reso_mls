from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class ListingCard(BaseModel):
    """Minimal listing card for list views."""
    id: int
    address: str
    city: str
    state: str
    price: int
    beds: int
    baths: float
    sqft: int
    status: str
    property_type: str
    image_url: Optional[str] = None
    source: str = "mls"   # "mls" | "seller"


class ListingDetail(BaseModel):
    """Full listing detail for single property view."""
    id: int
    address: str
    city: str
    state: str
    zip_code: str
    price: int
    beds: int
    baths: float
    sqft: int
    lot_sqft: int
    status: str
    property_type: str
    year_built: int
    description: str
    latitude: float
    longitude: float
    image_url: Optional[str] = None
    source: str = "mls"   # "mls" | "seller"


class MapListingPin(BaseModel):
    """Lightweight listing pin for map display."""
    id: int
    latitude: float
    longitude: float
    price: int
    beds: Optional[int] = None
    baths: Optional[float] = None
    city: Optional[str] = None
    address: Optional[str] = None


class PriceHistoryEntry(BaseModel):
    """Price history entry for chart."""
    date: str
    price: int
    event: str = "Listed"


class ListingListRequest(BaseModel):
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    min_price: Optional[int] = None
    max_price: Optional[int] = None
    beds_min: Optional[int] = None
    beds_max: Optional[int] = None
    baths_min: Optional[float] = None
    sqft_min: Optional[int] = None
    property_type: Optional[str] = None
    status: Optional[str] = None
    sort: Optional[str] = Field("recommended", description="recommended, price_asc, price_desc, newest")
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=50)


class ListingMapRequest(BaseModel):
    bbox: str = Field(..., description="lng_min,lat_min,lng_max,lat_max")
    page: int = Field(1, ge=1)
    page_size: int = Field(100, ge=1, le=500)
