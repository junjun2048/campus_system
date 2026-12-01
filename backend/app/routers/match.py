from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user
from ..infra.response import ok
from ..schemas.section import MatchActionIn, MatchProfileIn
from ..services import match_service

router = APIRouter(prefix="/match", tags=["分区六·恋爱匹配"])


class PairCreateIn(BaseModel):
    other_id: int = Field(gt=0)


def _profile_dict(p):
    if p is None:
        return None
    return {
        "id": p.id, "user_id": p.user_id, "gender": p.gender, "grade": p.grade,
        "expect_gender": p.expect_gender, "interests": p.interests or [],
        "intro": p.intro, "is_active": p.is_active, "contact_set": bool(p.contact_enc),
    }


@router.get("/profile")
def get_profile(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(_profile_dict(match_service.my_profile(db, user)))


@router.put("/profile")
def put_profile(data: MatchProfileIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    p = match_service.upsert_profile(db, user, data)
    return ok(_profile_dict(p), msg="问卷已保存（联系方式已加密存储）")


@router.get("/recommendations")
def recommendations(limit: int = 10, offset: int = 0, user=Depends(get_current_user),
                    db: Session = Depends(get_db)):
    return ok(match_service.recommendations(db, user, limit, offset))


@router.get("/pairs")
def my_pairs(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(match_service.my_pairs(db, user))


@router.post("/pairs")
def create_pair(data: PairCreateIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    pair = match_service.create_or_get_pair(db, user, data.other_id)
    return ok(match_service.pair_to_dict(db, pair, user), msg="已发起匹配，等待双方同意")


@router.post("/skip")
def skip(data: PairCreateIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    """推荐里「不感兴趣」：不再推荐该用户，对方不会收到任何通知。"""
    return ok(match_service.skip_candidate(db, user, data.other_id), msg="已忽略")


@router.post("/pairs/{pair_id}/action")
def pair_action(pair_id: int, data: MatchActionIn, user=Depends(get_current_user),
                db: Session = Depends(get_db)):
    pair = match_service.pair_action(db, user, pair_id, data.action)
    return ok(match_service.pair_to_dict(db, pair, user), msg="已处理")


@router.post("/pairs/{pair_id}/reveal")
def reveal(pair_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(match_service.reveal(db, user, pair_id), msg="已解密联系方式")
