from typing import Any, Generic, Optional, TypeVar, List
from pydantic import BaseModel

T = TypeVar("T")


class APIError(BaseModel):
    code: str
    message: str
    detail: Optional[str] = None


class APIMeta(BaseModel):
    total_count: Optional[int] = None
    page: Optional[int] = None
    page_size: Optional[int] = None
    has_more: Optional[bool] = None
    request_time_ms: Optional[float] = None


class APIResponse(BaseModel, Generic[T]):
    data: T
    meta: Optional[APIMeta] = None
    errors: Optional[List[APIError]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "data": {},
                "meta": {"total_count": 100, "page": 1, "page_size": 20},
                "errors": None,
            }
        }
