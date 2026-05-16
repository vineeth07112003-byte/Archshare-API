from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.users import UserPublic
from app.schemas.posts import PostListItem


class AdminStatsResponse(BaseModel):
    total_users: int = Field(ge=0, default=0)
    total_posts: int = Field(ge=0, default=0)
    total_comments: int = Field(ge=0, default=0)
    total_views: int = Field(ge=0, default=0)
    total_likes: int = Field(ge=0, default=0)
    total_shares: int = Field(ge=0, default=0)
    pending_reports: int = Field(ge=0, default=0)
    new_users_30d: int = Field(ge=0, default=0)


class Category(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None


class CreateCategoryRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    slug: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None


class DeleteCategoryResponse(BaseModel):
    message: str = Field(default="Category deleted")


class SuspendUserResponse(BaseModel):
    message: str = Field(default="User suspended")


class AdminUsersResponse(BaseModel):
    users: list[UserPublic]


class AdminPostsResponse(BaseModel):
    posts: list[PostListItem]


class AdminDeletePostResponse(BaseModel):
    message: str = Field(default="Post removed by admin")


class Report(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reporter_id: int
    post_id: int
    reason: str
    status: str
    created_at: datetime
    reporter: Optional[UserPublic] = None


class AdminReportsResponse(BaseModel):
    reports: list[Report]


class ResolveReportResponse(BaseModel):
    message: str = Field(default="Report updated")

