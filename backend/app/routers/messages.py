from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user
from ..infra.response import ok
from ..schemas.interaction import MessageIn
from ..services import message_service

router = APIRouter(prefix="/messages", tags=["站内消息"])


@router.post("")
def send(data: MessageIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(message_service.send_message(db, user, data.receiver_id, data.body), msg="已发送")


@router.get("/conversations")
def conversations(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(message_service.conversations(db, user))


@router.get("/unread-count")
def unread_count(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok({"unread": message_service.unread_total(db, user)})


@router.get("/thread/{partner_id}")
def thread(partner_id: int, page: int = 1, page_size: int = 50,
           user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(message_service.thread(db, user, partner_id, page, page_size))


@router.post("/read/{partner_id}")
def mark_read(partner_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok({"marked": message_service.mark_read(db, user, partner_id)})
