from fastapi import APIRouter, Depends

from app.schemas.admin import (
    AdminDeletePostResponse,
    AdminPostsResponse,
    AdminReportsResponse,
    AdminStatsResponse,
    AdminUsersResponse,
    Category,
    CreateCategoryRequest,
    DeleteCategoryResponse,
    SuspendUserResponse,
)
from app.services.admin_service import AdminService
from app.utils.dependencies import require_admin

router = APIRouter(prefix="/admin", tags=["admin"])

_admin = [Depends(require_admin)]


@router.get("/dashboard", response_model=AdminStatsResponse, dependencies=_admin)
def dashboard() -> AdminStatsResponse:
    return AdminService.stats()


@router.get("/users", response_model=AdminUsersResponse, dependencies=_admin)
def users() -> AdminUsersResponse:
    return AdminService.users()


@router.put("/users/{id}/suspend", response_model=SuspendUserResponse, dependencies=_admin)
def suspend_user(id: int) -> SuspendUserResponse:
    return AdminService.suspend_user(id)


@router.get("/posts", response_model=AdminPostsResponse, dependencies=_admin)
def posts() -> AdminPostsResponse:
    return AdminService.posts()


@router.delete("/posts/{id}", response_model=AdminDeletePostResponse, dependencies=_admin)
def delete_post(id: int) -> AdminDeletePostResponse:
    return AdminService.delete_post(id)


@router.get("/reports", response_model=AdminReportsResponse, dependencies=_admin)
def reports() -> AdminReportsResponse:
    return AdminService.reports()


@router.post("/categories", response_model=Category, dependencies=_admin)
def create_category(payload: CreateCategoryRequest) -> Category:
    return AdminService.create_category(payload)


@router.delete("/categories/{id}", response_model=DeleteCategoryResponse, dependencies=_admin)
def delete_category(id: int) -> DeleteCategoryResponse:
    return AdminService.delete_category(id)
