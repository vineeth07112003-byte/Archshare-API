from fastapi import APIRouter, Depends, Query

from app.schemas.notifications import ListNotificationsResponse, MarkReadResponse
from app.services.notification_service import NotificationService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=ListNotificationsResponse)
def list_notifications(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
) -> ListNotificationsResponse:
    return NotificationService.list_for_user(int(current_user["id"]), page=page, page_size=page_size)


@router.put("/read-all", response_model=MarkReadResponse)
def mark_all_read(current_user: dict = Depends(get_current_user)) -> MarkReadResponse:
    return NotificationService.mark_all_read(int(current_user["id"]))


@router.put("/{id}/read", response_model=MarkReadResponse)
def mark_read(id: int, current_user: dict = Depends(get_current_user)) -> MarkReadResponse:
    return NotificationService.mark_read(id, int(current_user["id"]))
