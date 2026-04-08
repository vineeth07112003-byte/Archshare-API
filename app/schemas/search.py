from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.posts import PostListItem


class SearchQuery(BaseModel):
    q: str | None = Field(default=None, max_length=200)
    category: str | None = Field(default=None, max_length=60)
    location: str | None = Field(default=None, max_length=120)
    year: int | None = Field(default=None, ge=1800, le=2200)
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=20, ge=1, le=100)


class SearchResponse(BaseModel):
    results: list[PostListItem]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    limit: int = Field(ge=1, le=100)

