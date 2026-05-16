from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.schemas.users import FollowResponse, UnfollowResponse, UpdateMeRequest, UserMe, UserProfileResponse
from app.services.user_service import UserService
from app.utils.dependencies import get_current_user, get_optional_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserMe)
def get_me(current_user: dict = Depends(get_current_user)) -> UserMe:
    return UserService.get_me(int(current_user["id"]))


@router.put("/me", response_model=UserMe)
def update_me(
    payload: UpdateMeRequest,
    current_user: dict = Depends(get_current_user),
) -> UserMe:
    return UserService.update_me(int(current_user["id"]), payload)


@router.get("/{username}/posts")
def get_user_posts(
    username: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=100),
) -> dict:
    return UserService.get_posts(username, page, page_size)


@router.get("/{username}", response_model=UserProfileResponse)
def get_user(
    username: str,
    current_user: Optional[dict] = Depends(get_optional_user),
) -> UserProfileResponse:
    viewer_id = int(current_user["id"]) if current_user else None
    return UserService.get_profile(username, viewer_id)


@router.post("/{username}/follow", response_model=FollowResponse)
def follow_user(username: str, current_user: dict = Depends(get_current_user)) -> FollowResponse:
    return UserService.follow(int(current_user["id"]), username)


@router.delete("/{username}/follow", response_model=UnfollowResponse)
def unfollow_user(username: str, current_user: dict = Depends(get_current_user)) -> UnfollowResponse:
    return UserService.unfollow(int(current_user["id"]), username)
