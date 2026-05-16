from __future__ import annotations

from fastapi import HTTPException, status

from app.clients.supabase_client import get_supabase
from app.schemas.comments import Comment, CreateCommentRequest


class CommentService:
    @staticmethod
    def create(post_id: int, user_id: int, payload: CreateCommentRequest, parent_id: int | None = None) -> Comment:
        sb = get_supabase()
        if not sb.table("posts").select("id").eq("id", post_id).execute().data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

        result = sb.table("comments").insert({
            "post_id": post_id,
            "user_id": user_id,
            "parent_id": parent_id,
            "content": payload.content,
        }).execute()
        return Comment(**result.data[0])

    @staticmethod
    def reply_to_comment(parent_comment_id: int, user_id: int, payload: CreateCommentRequest) -> Comment:
        sb = get_supabase()
        result = sb.table("comments").select("post_id").eq("id", parent_comment_id).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
        return CommentService.create(result.data[0]["post_id"], user_id, payload, parent_id=parent_comment_id)

    @staticmethod
    def list_for_post(post_id: int) -> list[Comment]:
        sb = get_supabase()
        result = sb.table("comments").select("*").eq("post_id", post_id).order("created_at").execute()
        return [Comment(**row) for row in result.data]
