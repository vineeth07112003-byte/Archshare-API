from __future__ import annotations

import os
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from storage3.utils import StorageException

from app.clients.supabase_client import (
    map_storage_error,
    object_key_from_public_url,
    storage_public_url,
    storage_remove,
    storage_upload,
)
from app.schemas.uploads import DeleteImageRequest, DeleteImageResponse, UploadImageResponse

ALLOWED_TYPES = {"image/jpeg", "image/png"}
MAX_SIZE_BYTES = 10 * 1024 * 1024


class UploadService:
    @staticmethod
    async def upload_image(user_id: int, file: UploadFile) -> UploadImageResponse:
        content = await file.read()
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only JPG/PNG allowed")
        if len(content) > MAX_SIZE_BYTES:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File exceeds 10MB")

        mime = file.content_type if file.content_type in ALLOWED_TYPES else "image/jpeg"
        ext = os.path.splitext(file.filename or "image.jpg")[1].lower()
        if ext not in (".jpg", ".jpeg", ".png"):
            ext = ".jpg" if mime == "image/jpeg" else ".png"

        path = f"uploads/{user_id}/{uuid4().hex}{ext}"

        try:
            storage_upload(path, content, mime)
        except StorageException as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Storage upload failed: {map_storage_error(exc)}",
            ) from exc

        return UploadImageResponse(url=storage_public_url(path))  # type: ignore[arg-type]

    @staticmethod
    def delete_image(user_id: int, payload: DeleteImageRequest) -> DeleteImageResponse:
        try:
            key = object_key_from_public_url(str(payload.image_url))
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        if not key.startswith(f"uploads/{user_id}/"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to delete this object")

        try:
            storage_remove([key])
        except StorageException as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Storage delete failed: {map_storage_error(exc)}",
            ) from exc

        return DeleteImageResponse()
