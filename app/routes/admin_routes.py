from fastapi import APIRouter, Depends

from app.schemas.admin import (
    AdminDeletePostResponse,
    AdminPostsResponse,
    AdminReportsResponse,
    AdminStatsResponse,
    AdminUsersResponse,
    SuspendUserResponse,
)
from app.services.admin_service import AdminService
from app.utils.dependencies import require_admin

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/stats", response_model=AdminStatsResponse)
def stats() -> AdminStatsResponse:
    return AdminService.stats()


@router.get("/users", response_model=AdminUsersResponse)
def users() -> AdminUsersResponse:
    return AdminService.users()


@router.put("/users/{id}/suspend", response_model=SuspendUserResponse)
def suspend_user(id: int) -> SuspendUserResponse:
    return AdminService.suspend_user(id)


@router.get("/posts", response_model=AdminPostsResponse)
def posts() -> AdminPostsResponse:
    return AdminService.posts()


@router.delete("/posts/{id}", response_model=AdminDeletePostResponse)
def delete_post(id: int) -> AdminDeletePostResponse:
    return AdminService.delete_post(id)


@router.get("/reports", response_model=AdminReportsResponse)
def reports() -> AdminReportsResponse:
    return AdminService.reports()
