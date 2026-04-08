from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.clients.ssms_client import get_db
from app.schemas.users import FollowResponse, UnfollowResponse, UpdateMeRequest, UserMe, UserPublic
from app.services.user_service import UserService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/{username}", response_model=UserPublic)
def get_user(username: str, db: Session = Depends(get_db)) -> UserPublic:
    return UserService.get_by_username(db, username)


@router.put("/me", response_model=UserMe)
def update_me(
    payload: UpdateMeRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> UserMe:
    return UserService.update_me(db, int(current_user["id"]), payload)


@router.post("/{id}/follow", response_model=FollowResponse)
def follow_user(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> FollowResponse:
    return UserService.follow(db, int(current_user["id"]), id)


@router.delete("/{id}/follow", response_model=UnfollowResponse)
def unfollow_user(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> UnfollowResponse:
    return UserService.unfollow(db, int(current_user["id"]), id)
