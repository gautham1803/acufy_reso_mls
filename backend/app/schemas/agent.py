from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class AgentBase(BaseModel):
    member_full_name: Optional[str] = None
    member_email: Optional[str] = None
    member_direct_phone: Optional[str] = None
    member_mobile_phone: Optional[str] = None
    member_bio: Optional[str] = None
    job_title: Optional[str] = None


class AgentCard(AgentBase):
    id: int
    photo_url: Optional[str] = None
    city: Optional[str]
    office_name: Optional[str] = None
    closed_sales: int = Field(0, description="Number of closed sales")
    total_value: float = Field(0, description="Total transaction value")
    price_range: Optional[str] = Field(None, description="Min and max price range")
    average_price: float = Field(0, description="Average sale price")

    class Config:
        from_attributes = True


class AgentProfile(AgentBase):
    id: int
    photo_url: Optional[str] = None
    city: Optional[str]
    state_or_province: Optional[str]
    office_name: Optional[str]
    office_phone: Optional[str]
    member_languages: Optional[List[str]] = None
    member_designation: Optional[List[str]] = None

    # Stats (computed from database)
    closed_sales: int = Field(0, description="Closed sales in past 5 years")
    total_value: float = Field(0, description="Total transaction value")
    price_range_min: Optional[float] = None
    price_range_max: Optional[float] = None
    average_price: float = Field(0, description="Average sale price")

    class Config:
        from_attributes = True


class AgentListRequest(BaseModel):
    city: Optional[str] = None
    specialisation: Optional[str] = None
    language: Optional[str] = None
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=50)
