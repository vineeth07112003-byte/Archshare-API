from __future__ import annotations

from fastapi import HTTPException, status

from app.clients.supabase_client import get_supabase
from app.helpers.notification_helper import create_notification
from app.schemas.comments import Comment, CreateCommentRequest


def _flat(row: dict) -> Comment:
    user = row.pop("users", None) or {}
    return Comment(
        id=row["id"],
        post_id=row["post_id"],
        user_id=row["user_id"],
        parent_id=row.get("parent_id"),
        content=row["content"],
        created_at=row["created_at"],
        username=user.get("username", ""),
        profile_image_url=user.get("profile_image_url"),
    )


class CommentService:
    @staticmethod
    def create(user_id: int, payload: CreateCommentRequest) -> Comment:
        sb = get_supabase()
        post = sb.table("posts").select("id, user_id").eq("id", payload.post_id).execute().data
        if not post:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        post_owner_id = post[0]["user_id"]

        result = sb.table("comments").insert({
            "post_id": payload.post_id,
            "user_id": user_id,
            "parent_id": payload.parent_id,
            "content": payload.content,
        }).execute()
        row = result.data[0]

        # Notify: reply → notify parent comment author; otherwise → notify post owner
        if payload.parent_id:
            parent = sb.table("comments").select("user_id").eq("id", payload.parent_id).execute().data
            if parent:
                create_notification(sb, recipient_id=parent[0]["user_id"], actor_id=user_id, type_="reply", post_id=payload.post_id)
        else:
            create_notification(sb, recipient_id=post_owner_id, actor_id=user_id, type_="comment", post_id=payload.post_id)

        users = sb.table("users").select("username, profile_image_url").eq("id", user_id).execute().data
        user_data = users[0] if users else {}
        return Comment(
            id=row["id"],
            post_id=row["post_id"],
            user_id=row["user_id"],
            parent_id=row.get("parent_id"),
            content=row["content"],
            created_at=row["created_at"],
            username=user_data.get("username", ""),
            profile_image_url=user_data.get("profile_image_url"),
        )

    @staticmethod
    def list_for_post(post_id: int) -> list[Comment]:
        sb = get_supabase()
        rows = (
            sb.table("comments")
            .select("*, users(username, profile_image_url)")
            .eq("post_id", post_id)
            .order("created_at")
            .execute()
            .data
        )
        return [_flat(dict(row)) for row in rows]

    @staticmethod
    def delete(comment_id: int, user_id: int) -> dict:
        sb = get_supabase()
        result = sb.table("comments").select("user_id").eq("id", comment_id).execute()
        if not result.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
        if result.data[0]["user_id"] != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")
        sb.table("comments").delete().eq("id", comment_id).execute()
        return {"message": "Comment deleted"}
