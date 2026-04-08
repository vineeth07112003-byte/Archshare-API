from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.clients.ssms_client import get_db
from app.schemas.posts import CreatePostRequest, CreatePostResponse, DeletePostResponse, PostDetail, UpdatePostRequest, UpdatePostResponse
from app.services.post_service import PostService
from app.utils.dependencies import get_current_user, get_optional_user

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post("", response_model=CreatePostResponse)
def create_post(
    payload: CreatePostRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> CreatePostResponse:
    return PostService.create(db, int(current_user["id"]), payload)


@router.get("")
def list_posts(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> dict:
    return PostService.list_posts(db, page, limit)


@router.get("/{slug}", response_model=PostDetail)
def get_post(
    slug: str,
    db: Session = Depends(get_db),
    current_user: dict | None = Depends(get_optional_user),
) -> PostDetail:
    vid = int(current_user["id"]) if current_user else None
    return PostService.get_by_slug(db, slug, viewer_id=vid)


@router.put("/{id}", response_model=UpdatePostResponse)
def update_post(
    id: int,
    payload: UpdatePostRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> UpdatePostResponse:
    return PostService.update(db, id, int(current_user["id"]), payload)


@router.delete("/{id}", response_model=DeletePostResponse)
def delete_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> DeletePostResponse:
    return PostService.delete(db, id, int(current_user["id"]), str(current_user.get("role", "user")))
