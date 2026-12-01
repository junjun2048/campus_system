from pydantic import BaseModel, model_validator

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user
from ..infra.response import ok, page
from ..schemas.user import UpdateProfileIn, UserOut
from ..services import user_service

router = APIRouter(prefix="/users", tags=["个人中心"])


class DeactivateIn(BaseModel):
    password: str = ""

    @model_validator(mode="after")
    def require_password(self):
        if not self.password.strip():
            raise ValueError("请输入密码")
        return self


@router.get("/me/reviews")
def my_reviews(user=Depends(get_current_user), db: Session = Depends(get_db)):
    """我收到的交易评价与平均分。"""
    return ok(user_service.reviews_received(db, user))


@router.delete("/me")
def deactivate(data: DeactivateIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    """注销账号（清除个人信息并禁止登录）。"""
    user_service.deactivate_account(db, user, data.password)
    return ok(None, msg="账号已注销")


@router.get("/me")
def get_me(user=Depends(get_current_user)):
    return ok(UserOut.model_validate(user).model_dump())


@router.put("/me")
def update_me(data: UpdateProfileIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    updated = user_service.update_profile(db, user, data)
    return ok(UserOut.model_validate(updated).model_dump(), msg="资料已更新")


@router.get("/me/posts")
def my_posts(page_no: int = Query(1, alias="page"), page_size: int = Query(10, le=50),
             user=Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = user_service.my_posts(db, user, page_no, page_size)
    return ok(page(items, total, page_no, page_size))


@router.get("/me/favorites")
def my_favorites(page_no: int = Query(1, alias="page"), page_size: int = Query(10, le=50),
                 user=Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = user_service.my_favorites(db, user, page_no, page_size)
    return ok(page(items, total, page_no, page_size))


@router.get("/me/signups")
def my_signups(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(user_service.my_signups(db, user))


@router.get("/me/stats")
def my_stats(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(user_service.my_stats(db, user))


@router.get("/{user_id}")
def public_profile(user_id: int, db: Session = Depends(get_db)):
    u = user_service.get_user(db, user_id)
    return ok({"id": u.id, "nickname": u.nickname or u.username, "avatar": u.avatar,
               "role": u.role, "credit": u.credit})
