from fastapi import APIRouter, Depends

from app.schemas.interactions import LikeResponse, SaveResponse, ShareRequest, ShareResponse, UnlikeResponse, UnsaveResponse
from app.services.interaction_service import InteractionService
from app.utils.dependencies import get_current_user

router = APIRouter(tags=["interactions"])


@router.post("/posts/{id}/like", response_model=LikeResponse)
def like_post(id: int, current_user: dict = Depends(get_current_user)) -> LikeResponse:
    return InteractionService.like(id, int(current_user["id"]))


@router.delete("/posts/{id}/like", response_model=UnlikeResponse)
def unlike_post(id: int, current_user: dict = Depends(get_current_user)) -> UnlikeResponse:
    return InteractionService.unlike(id, int(current_user["id"]))


@router.post("/posts/{id}/save", response_model=SaveResponse)
def save_post(id: int, current_user: dict = Depends(get_current_user)) -> SaveResponse:
    return InteractionService.save(id, int(current_user["id"]))


@router.delete("/posts/{id}/save", response_model=UnsaveResponse)
def unsave_post(id: int, current_user: dict = Depends(get_current_user)) -> UnsaveResponse:
    return InteractionService.unsave(id, int(current_user["id"]))


@router.post("/posts/{id}/share", response_model=ShareResponse)
def share_post(
    id: int,
    payload: ShareRequest,
    current_user: dict = Depends(get_current_user),
) -> ShareResponse:
    return InteractionService.share(id, int(current_user["id"]), payload.platform)
