from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user
from ..infra.response import ok
from ..schemas.section import CarpoolInviteIn, CarpoolSignupIn, SignupReviewIn
from ..services import signup_service

router = APIRouter(prefix="/carpool", tags=["分区三·拼车"])


@router.post("/posts/{post_id}/signup")
def signup(post_id: int, data: CarpoolSignupIn, user=Depends(get_current_user),
           db: Session = Depends(get_db)):
    s = signup_service.carpool_signup(db, user, post_id, data.seats, data.note, data.contact)
    return ok({"id": s.id, "status": s.status, "seats": s.seats}, msg="报名申请已提交")


@router.post("/posts/{post_id}/invite")
def invite(post_id: int, data: CarpoolInviteIn, user=Depends(get_current_user),
           db: Session = Depends(get_db)):
    result = signup_service.carpool_invite(db, user, post_id, data.target_post_id)
    return ok(result, msg="拼车匹配邀请已发送")


@router.get("/posts/{post_id}/signups")
def signups(post_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = signup_service.carpool_signups(db, user, post_id)
    return ok([{"id": s.id, "user_id": s.user_id, "seats": s.seats,
                "status": s.status, "note": s.note} for s in rows])


@router.get("/signups/{signup_id}/contacts")
def contacts(signup_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(signup_service.carpool_contacts(db, user, signup_id))


@router.post("/signups/{signup_id}/review")
def review(signup_id: int, data: SignupReviewIn, user=Depends(get_current_user),
           db: Session = Depends(get_db)):
    s = signup_service.carpool_review(db, user, signup_id, data.action)
    return ok({"id": s.id, "status": s.status}, msg="已处理")


@router.delete("/signups/{signup_id}")
def cancel(signup_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    """申请人取消报名（已通过的会释放座位）。"""
    s = signup_service.carpool_cancel(db, user, signup_id)
    return ok({"id": s.id, "status": s.status}, msg="已取消报名")
