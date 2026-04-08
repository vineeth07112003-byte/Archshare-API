from fastapi import APIRouter, Depends, File, UploadFile

from app.schemas.uploads import DeleteImageRequest, DeleteImageResponse, UploadImageResponse
from app.services.upload_service import UploadService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("/upload-image", response_model=UploadImageResponse)
async def upload_image(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
) -> UploadImageResponse:
    return await UploadService.upload_image(int(current_user["id"]), file)


@router.delete("/image", response_model=DeleteImageResponse)
def delete_image(
    payload: DeleteImageRequest,
    current_user: dict = Depends(get_current_user),
) -> DeleteImageResponse:
    return UploadService.delete_image(int(current_user["id"]), payload)
