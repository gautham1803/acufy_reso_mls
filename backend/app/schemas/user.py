from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=8)
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserProfile(BaseModel):
    id: int
    email: str
    username: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    preferred_location: Optional[str] = None
    price_range_min: Optional[int] = None
    price_range_max: Optional[int] = None
    bedrooms_min: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserPreferences(BaseModel):
    preferred_location: Optional[str] = None
    price_range_min: Optional[int] = None
    price_range_max: Optional[int] = None
    bedrooms_min: Optional[int] = None
    preferred_property_types: Optional[str] = None


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserProfile


class FavouriteAdd(BaseModel):
    listing_id: int


class TourRequest(BaseModel):
    listing_id: int
    preferred_date: str = Field(..., description="ISO format date")
    preferred_time: Optional[str] = Field(None, description="morning, afternoon, evening")
    tour_type: Optional[str] = Field(None, description="in-person or virtual")
    notes: Optional[str] = None
