from fastapi import APIRouter

from app.schemas.admin import Category
from app.services.admin_service import AdminService

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[Category])
def list_categories() -> list[Category]:
    return AdminService.categories()
