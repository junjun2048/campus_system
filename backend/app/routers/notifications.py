from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user
from ..infra.response import ok, page
from ..services import notification_service

router = APIRouter(prefix="/notifications", tags=["站内通知"])


@router.get("")
def list_notifications(unread_only: bool = False,
                       page_no: int = Query(1, alias="page"), page_size: int = Query(20, le=100),
                       user=Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = notification_service.list_notifications(db, user, page_no, page_size, unread_only)
    return ok(page(items, total, page_no, page_size,
                   unread=notification_service.unread_count(db, user)))


@router.get("/unread-count")
def unread_count(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok({"unread": notification_service.unread_count(db, user)})


@router.post("/read")
def mark_read(notification_id: int | None = None, user=Depends(get_current_user),
              db: Session = Depends(get_db)):
    changed = notification_service.mark_read(db, user, notification_id)
    return ok({"changed": changed, "unread": notification_service.unread_count(db, user)},
              msg="已标记为已读")
