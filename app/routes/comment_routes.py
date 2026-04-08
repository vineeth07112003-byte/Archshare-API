from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.clients.ssms_client import get_db
from app.schemas.comments import Comment, CreateCommentRequest
from app.services.comment_service import CommentService
from app.utils.dependencies import get_current_user

router = APIRouter(tags=["comments"])


@router.post("/posts/{id}/comments", response_model=Comment)
def create_comment(
    id: int,
    payload: CreateCommentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> Comment:
    return CommentService.create(db, id, int(current_user["id"]), payload)


@router.get("/posts/{id}/comments", response_model=list[Comment])
def list_comments(id: int, db: Session = Depends(get_db)) -> list[Comment]:
    return CommentService.list_for_post(db, id)


@router.post("/comments/{id}/reply", response_model=Comment)
def reply_comment(
    id: int,
    payload: CreateCommentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> Comment:
    return CommentService.reply_to_comment(db, id, int(current_user["id"]), payload)
