from fastapi import APIRouter, Depends

from app.schemas.comments import Comment, CreateCommentRequest
from app.services.comment_service import CommentService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/comments", tags=["comments"])


@router.get("/{post_id}", response_model=list[Comment])
def list_comments(post_id: int) -> list[Comment]:
    return CommentService.list_for_post(post_id)


@router.post("", response_model=Comment)
def create_comment(
    payload: CreateCommentRequest,
    current_user: dict = Depends(get_current_user),
) -> Comment:
    return CommentService.create(int(current_user["id"]), payload)


@router.delete("/{id}")
def delete_comment(id: int, current_user: dict = Depends(get_current_user)) -> dict:
    return CommentService.delete(id, int(current_user["id"]))
