from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user
from ..infra.response import ok
from ..schemas.section import SignupIn, SignupReviewIn
from ..services import signup_service

router = APIRouter(prefix="/activity", tags=["分区四·校园活动"])


@router.post("/posts/{post_id}/signup")
def signup(post_id: int, data: SignupIn, user=Depends(get_current_user),
           db: Session = Depends(get_db)):
    s = signup_service.activity_signup(db, user, post_id, data.note)
    return ok({"id": s.id, "status": s.status}, msg="报名申请已提交")


@router.get("/posts/{post_id}/signups")
def signups(post_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = signup_service.activity_signups(db, user, post_id)
    return ok([{"id": s.id, "user_id": s.user_id, "status": s.status, "note": s.note} for s in rows])


@router.post("/signups/{signup_id}/review")
def review(signup_id: int, data: SignupReviewIn, user=Depends(get_current_user),
           db: Session = Depends(get_db)):
    s = signup_service.activity_review(db, user, signup_id, data.action)
    return ok({"id": s.id, "status": s.status}, msg="已处理")


@router.delete("/signups/{signup_id}")
def cancel(signup_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    s = signup_service.activity_cancel(db, user, signup_id)
    return ok({"id": s.id, "status": s.status}, msg="已取消报名")
