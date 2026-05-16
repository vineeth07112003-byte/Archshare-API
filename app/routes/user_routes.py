from fastapi import APIRouter, Depends

from app.schemas.users import FollowResponse, UnfollowResponse, UpdateMeRequest, UserMe, UserPublic
from app.services.user_service import UserService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/{username}", response_model=UserPublic)
def get_user(username: str) -> UserPublic:
    return UserService.get_by_username(username)


@router.put("/me", response_model=UserMe)
def update_me(
    payload: UpdateMeRequest,
    current_user: dict = Depends(get_current_user),
) -> UserMe:
    return UserService.update_me(int(current_user["id"]), payload)


@router.post("/{id}/follow", response_model=FollowResponse)
def follow_user(id: int, current_user: dict = Depends(get_current_user)) -> FollowResponse:
    return UserService.follow(int(current_user["id"]), id)


@router.delete("/{id}/follow", response_model=UnfollowResponse)
def unfollow_user(id: int, current_user: dict = Depends(get_current_user)) -> UnfollowResponse:
    return UserService.unfollow(int(current_user["id"]), id)
