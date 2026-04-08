from __future__ import annotations

from typing import Any

from fastapi import Depends, Header, HTTPException, status
from jose import JWTError
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.clients.ssms_client import get_db, row_to_dict
from app.helpers.auth_helpers import decode_access_token


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")

    token = authorization.replace("Bearer ", "", 1).strip()
    try:
        payload = decode_access_token(token)
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    row = db.execute(
        text(
            """
            SELECT id, username, email, role, status
            FROM users
            WHERE id = :id
            """
        ),
        {"id": user_id},
    ).first()
    user = row_to_dict(row)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


def require_admin(user: dict = Depends(get_current_user)) -> dict[str, Any]:
    if user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    return user


def get_optional_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict[str, Any] | None:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.replace("Bearer ", "", 1).strip()
    try:
        payload = decode_access_token(token)
    except JWTError:
        return None
    user_id = payload.get("user_id")
    if not user_id:
        return None
    row = db.execute(
        text(
            """
            SELECT id, username, email, role, status
            FROM users
            WHERE id = :id
            """
        ),
        {"id": user_id},
    ).first()
    user = row_to_dict(row)
    return user if user else None

