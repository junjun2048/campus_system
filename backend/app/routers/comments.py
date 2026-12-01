from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user, get_optional_user
from ..infra.response import ok
from ..schemas.interaction import CommentIn
from ..services import social_service

router = APIRouter(prefix="/comments", tags=["留言"])


@router.post("")
def add_comment(data: CommentIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    comment = social_service.add_comment(db, user, data.post_id, data.body, data.parent_id, data.is_anonymous)
    return ok(comment, msg="留言成功")


@router.get("/post/{post_id}")
def list_comments(post_id: int, viewer=Depends(get_optional_user), db: Session = Depends(get_db)):
    return ok(social_service.list_comments(db, post_id, viewer))


@router.delete("/{comment_id}")
def delete_comment(comment_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    social_service.delete_comment(db, user, comment_id)
    return ok(None, msg="已删除")
