from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.clients.ssms_client import get_db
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
def stats(db: Session = Depends(get_db)) -> AdminStatsResponse:
    return AdminService.stats(db)


@router.get("/users", response_model=AdminUsersResponse)
def users(db: Session = Depends(get_db)) -> AdminUsersResponse:
    return AdminService.users(db)


@router.put("/users/{id}/suspend", response_model=SuspendUserResponse)
def suspend_user(id: int, db: Session = Depends(get_db)) -> SuspendUserResponse:
    return AdminService.suspend_user(db, id)


@router.get("/posts", response_model=AdminPostsResponse)
def posts(db: Session = Depends(get_db)) -> AdminPostsResponse:
    return AdminService.posts(db)


@router.delete("/posts/{id}", response_model=AdminDeletePostResponse)
def delete_post(id: int, db: Session = Depends(get_db)) -> AdminDeletePostResponse:
    return AdminService.delete_post(db, id)


@router.get("/reports", response_model=AdminReportsResponse)
def reports(db: Session = Depends(get_db)) -> AdminReportsResponse:
    return AdminService.reports(db)
