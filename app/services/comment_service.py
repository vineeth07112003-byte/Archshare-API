from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.comments import Comment, CreateCommentRequest


class CommentService:
    @staticmethod
    def create(db: Session, post_id: int, user_id: int, payload: CreateCommentRequest, parent_id: int | None = None) -> Comment:
        exists = db.execute(text("SELECT id FROM posts WHERE id=:id"), {"id": post_id}).first()
        if not exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

        row = db.execute(
            text(
                """
                INSERT INTO comments (post_id, user_id, parent_id, content, created_at)
                OUTPUT INSERTED.id, INSERTED.post_id, INSERTED.user_id, INSERTED.parent_id, INSERTED.content, INSERTED.created_at
                VALUES (:post_id, :user_id, :parent_id, :content, SYSUTCDATETIME())
                """
            ),
            {"post_id": post_id, "user_id": user_id, "parent_id": parent_id, "content": payload.content},
        ).first()
        db.commit()
        return Comment(**dict(row._mapping))

    @staticmethod
    def reply_to_comment(
        db: Session, parent_comment_id: int, user_id: int, payload: CreateCommentRequest
    ) -> Comment:
        row = db.execute(text("SELECT post_id FROM comments WHERE id=:id"), {"id": parent_comment_id}).first()
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
        return CommentService.create(db, int(row[0]), user_id, payload, parent_id=parent_comment_id)

    @staticmethod
    def list_for_post(db: Session, post_id: int) -> list[Comment]:
        rows = db.execute(
            text(
                """
                SELECT id, post_id, user_id, parent_id, content, created_at
                FROM comments
                WHERE post_id=:post_id
                ORDER BY created_at ASC
                """
            ),
            {"post_id": post_id},
        ).fetchall()
        return [Comment(**dict(row._mapping)) for row in rows]

