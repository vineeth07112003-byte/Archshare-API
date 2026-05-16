from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.schemas.users import UserPublic


class PostImage(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    image_url: HttpUrl
    description: Optional[str] = None
    display_order: int = Field(ge=0)
    created_at: datetime


class GalleryImageInput(BaseModel):
    url: HttpUrl
    description: Optional[str] = None


class GalleryImageOut(BaseModel):
    url: str
    description: Optional[str] = None


class PostStats(BaseModel):
    likes_count: int = Field(ge=0, default=0)
    comments_count: int = Field(ge=0, default=0)
    saves_count: int = Field(ge=0, default=0)
    views_count: int = Field(ge=0, default=0)
    shares_count: int = Field(ge=0, default=0)


class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    caption: Optional[str] = Field(default=None, max_length=300)
    description: Optional[str] = Field(default=None, max_length=5000)
    category_id: Optional[int] = None
    project_type: Optional[str] = Field(default=None, max_length=100)
    location: Optional[str] = Field(default=None, max_length=120)
    year: Optional[int] = Field(default=None, ge=1800, le=2200)
    area: Optional[float] = Field(default=None, ge=0)
    materials: Optional[str] = Field(default=None, max_length=500)


class CreatePostRequest(PostBase):
    cover_image_url: HttpUrl
    gallery_images: list[GalleryImageInput] = Field(default_factory=list, max_length=20)


class UpdatePostRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    caption: Optional[str] = Field(default=None, max_length=300)
    description: Optional[str] = Field(default=None, max_length=5000)
    category_id: Optional[int] = None
    project_type: Optional[str] = Field(default=None, max_length=100)
    location: Optional[str] = Field(default=None, max_length=120)
    year: Optional[int] = Field(default=None, ge=1800, le=2200)
    area: Optional[float] = Field(default=None, ge=0)
    materials: Optional[str] = Field(default=None, max_length=500)
    cover_image_url: Optional[HttpUrl] = None
    gallery_images: Optional[list[GalleryImageInput]] = None
    status: Optional[str] = Field(default=None, max_length=32)


class PostListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    slug: str
    caption: Optional[str] = None
    category_id: Optional[int] = None
    location: Optional[str] = None
    year: Optional[int] = None
    cover_image_url: Optional[HttpUrl] = None
    stats: Optional[PostStats] = None
    created_at: datetime


class PostDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    slug: str
    caption: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[int] = None
    project_type: Optional[str] = None
    location: Optional[str] = None
    year: Optional[int] = None
    area: Optional[float] = None
    materials: Optional[str] = None
    cover_image_url: Optional[HttpUrl] = None
    status: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    author: Optional[UserPublic] = None
    images: list[PostImage] = Field(default_factory=list)
    gallery_images: list[GalleryImageOut] = Field(default_factory=list)
    stats: PostStats = Field(default_factory=PostStats)
    is_liked: Optional[bool] = None
    is_saved: Optional[bool] = None


class CreatePostResponse(BaseModel):
    post_id: int
    slug: str
    title: str
    created_at: datetime


class UpdatePostResponse(BaseModel):
    post: PostDetail


class DeletePostResponse(BaseModel):
    message: str = Field(default="Post deleted")

