from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.clients.ssms_client import get_db
from app.schemas.notifications import ListNotificationsResponse, MarkReadResponse
from app.services.notification_service import NotificationService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=ListNotificationsResponse)
def list_notifications(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> ListNotificationsResponse:
    return NotificationService.list_for_user(db, int(current_user["id"]))


@router.put("/{id}/read", response_model=MarkReadResponse)
def mark_read(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> MarkReadResponse:
    return NotificationService.mark_read(db, id, int(current_user["id"]))
