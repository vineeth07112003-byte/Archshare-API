from __future__ import annotations

from datetime import datetime
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class APIError(BaseModel):
    code: str = Field(..., examples=["validation_error"])
    message: str = Field(..., examples=["Invalid request"])


class APIResponse(BaseModel, Generic[T]):
    model_config = ConfigDict(from_attributes=True)

    data: Optional[T] = None
    error: Optional[APIError] = None


class PaginationMeta(BaseModel):
    page: int = Field(ge=1, examples=[1])
    limit: int = Field(ge=1, le=100, examples=[20])
    total: int = Field(ge=0, examples=[123])


class PaginatedResponse(BaseModel, Generic[T]):
    model_config = ConfigDict(from_attributes=True)

    items: list[T]
    meta: PaginationMeta


class Timestamped(BaseModel):
    created_at: datetime

