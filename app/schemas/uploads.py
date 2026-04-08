from __future__ import annotations

from pydantic import BaseModel, HttpUrl, Field


class UploadImageResponse(BaseModel):
    url: HttpUrl


class DeleteImageRequest(BaseModel):
    image_url: HttpUrl


class DeleteImageResponse(BaseModel):
    message: str = Field(default="Image deleted")
