"""校园恋爱匹配：问卷 → 规则打分 → 双向同意后解密联系方式。"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.errors import BizError, ERR_FORBIDDEN, ERR_MATCH_LOCKED, ERR_NOT_FOUND, ERR_PARAM, ERR_STATE
from ..core.security import aes_decrypt, aes_encrypt, utcnow_naive
from ..infra.audit import record
from ..models.match import GENDERS, MatchPair, MatchProfile
from ..models.user import User

CONTACT_PURPOSE = "match_contact"


def upsert_profile(db: Session, user: User, data) -> MatchProfile:
    if data.gender not in GENDERS or data.expect_gender not in GENDERS:
        raise BizError(ERR_PARAM, f"性别取值需为 {GENDERS}")
    profile = db.scalar(select(MatchProfile).where(MatchProfile.user_id == user.id))
    if profile is None:
        profile = MatchProfile(user_id=user.id, contact_enc="")
        db.add(profile)
    profile.gender = data.gender
    profile.grade = data.grade
    profile.expect_gender = data.expect_gender
    profile.interests = list(data.interests or [])
    profile.intro = data.intro
    if data.contact:
        profile.contact_enc = aes_encrypt(data.contact, CONTACT_PURPOSE)   # 落库即密文
    record(db, user.id, "match.profile", f"user:{user.id}", "更新匹配问卷")
    db.commit()
    db.refresh(profile)
    return profile


def my_profile(db: Session, user: User) -> MatchProfile | None:
    return db.scalar(select(MatchProfile).where(MatchProfile.user_id == user.id))


def compute_score(a: MatchProfile, b: MatchProfile) -> tuple[float, str]:
    score = 0.0
    reasons: list[str] = []

    if _gender_ok(a, b):
        score += 40
        reasons.append("性别期望互配")
    else:
        reasons.append("性别期望不完全匹配")

    if a.grade and a.grade == b.grade:
        score += 15
        reasons.append("同年级")

    common = set(a.interests or []) & set(b.interests or [])
    if common:
        score += min(30.0, len(common) * 10.0)
        reasons.append("共同兴趣：" + "、".join(sorted(common)))

    if a.intro and b.intro:
        score += 5

    return round(score, 1), "；".join(reasons)


def _gender_ok(a: MatchProfile, b: MatchProfile) -> bool:
    a_ok = a.expect_gender in (b.gender, "other")
    b_ok = b.expect_gender in (a.gender, "other")
    return a_ok and b_ok


def _paired_user_ids(db: Session, user_id: int) -> set[int]:
    """已经建立过匹配关系（无论同意/拒绝/待定）的用户，不再重复推荐。"""
    rows = db.execute(
        select(MatchPair.user_a_id, MatchPair.user_b_id)
        .where((MatchPair.user_a_id == user_id) | (MatchPair.user_b_id == user_id))
    ).all()
    paired: set[int] = set()
    for a, b in rows:
        paired.add(b if a == user_id else a)
    return paired


def recommendations(db: Session, user: User, limit: int = 10, offset: int = 0) -> list[dict]:
    """按规则打分推荐。自动过滤已匹配过的人，因此每次进入/换一批都是新的人。"""
    me = my_profile(db, user)
    if me is None:
        raise BizError(ERR_STATE, "请先填写匹配问卷")

    paired = _paired_user_ids(db, user.id)
    if user.id in paired:
        paired.discard(user.id)

    others = db.scalars(
        select(MatchProfile).where(MatchProfile.user_id != user.id, MatchProfile.is_active.is_(True))
    ).all()

    results = []
    for other in others:
        if other.user_id in paired:
            continue                                   # 已匹配过 → 不再推荐
        if not _gender_ok(me, other) or not _gender_ok(other, me):
            continue
        score, reason = compute_score(me, other)
        partner = db.get(User, other.user_id)
        results.append({
            "user_id": other.user_id,
            "nickname": partner.nickname if partner else "",
            "gender": other.gender,
            "grade": other.grade,
            "interests": other.interests or [],
            "intro": other.intro,
            "score": score,
            "reason": reason,
        })
    results.sort(key=lambda x: x["score"], reverse=True)
    start = max(0, offset)
    return results[start:start + limit]


def _pair_key(x: int, y: int) -> tuple[int, int]:
    return (x, y) if x < y else (y, x)


def _agree(pair: MatchPair, user_id: int) -> None:
    """标记某一方同意；双方都同意则直接进入 both_agreed。"""
    if pair.user_a_id == user_id:
        pair.a_agreed = True
    else:
        pair.b_agreed = True
    if pair.a_agreed and pair.b_agreed:
        pair.status = "both_agreed"
        pair.revealed_at = utcnow_naive()


def _notify(db: Session, user_id: int, title: str, body: str = "", link: str = "") -> None:
    from .notification_service import notify
    notify(db, user_id, "match", title, body, link)


def create_or_get_pair(db: Session, user: User, other_id: int) -> MatchPair:
    """发起匹配。发起动作本身即代表「我方已同意」，只需等待对方回应。"""
    if other_id == user.id:
        raise BizError(ERR_PARAM, "不能与自己匹配")
    a_id, b_id = _pair_key(user.id, other_id)
    pair = db.scalar(
        select(MatchPair).where(MatchPair.user_a_id == a_id, MatchPair.user_b_id == b_id)
    )

    if pair is None:
        me = my_profile(db, user)
        other = db.scalar(select(MatchProfile).where(MatchProfile.user_id == other_id))
        if me is None or other is None:
            raise BizError(ERR_NOT_FOUND, "匹配资料不完整", http_status=404)
        score, reason = compute_score(me, other)
        pair = MatchPair(user_a_id=a_id, user_b_id=b_id, score=score, reason=reason, status="pending")
        db.add(pair)
        db.flush()

    if pair.status == "both_agreed":
        return pair                                   # 已双向同意，无需重复操作

    if pair.status == "rejected":                     # 之前拒绝过，重新发起则重置
        pair.a_agreed = False
        pair.b_agreed = False
        pair.status = "pending"
        pair.revealed_at = None

    _agree(pair, user.id)                             # 发起匹配 = 我方同意
    if pair.status == "both_agreed":
        for uid in (pair.user_a_id, pair.user_b_id):
            _notify(db, uid, "你们匹配成功了",
                    "双方都已同意，现在可以查看对方联系方式了。", "/match")
    else:
        _notify(db, other_id, "有人想和你认识",
                f"{user.nickname or user.username} 向你发起了匹配，快去回应吧。", "/match")
    record(db, user.id, "match.initiate", f"pair:{pair.id}", f"other={other_id}")
    db.commit()
    db.refresh(pair)
    return pair


def pair_action(db: Session, user: User, pair_id: int, action: str) -> MatchPair:
    pair = db.get(MatchPair, pair_id)
    if pair is None:
        raise BizError(ERR_NOT_FOUND, "匹配记录不存在", http_status=404)
    if user.id not in (pair.user_a_id, pair.user_b_id):
        raise BizError(ERR_FORBIDDEN, "无权操作该匹配", http_status=403)

    if action == "agree":
        _agree(pair, user.id)
        if pair.status == "both_agreed":
            for uid in (pair.user_a_id, pair.user_b_id):
                _notify(db, uid, "你们匹配成功了",
                        "双方都已同意，现在可以查看对方联系方式了。", "/match")
        else:
            other = pair.user_b_id if user.id == pair.user_a_id else pair.user_a_id
            _notify(db, other, "对方已同意你的匹配",
                    "对方已同意，只等你的回应了。", "/match")
    elif action == "reject":
        pair.status = "rejected"
        if user.id == pair.user_a_id:
            pair.a_agreed = False
        else:
            pair.b_agreed = False
    elif action == "skip":
        pair.status = "skipped"          # 不再出现在推荐中
    else:
        raise BizError(ERR_STATE, "动作需为 agree / reject / skip")

    record(db, user.id, f"match.{action}", f"pair:{pair.id}", f"status={pair.status}")
    db.commit()
    db.refresh(pair)
    return pair


def skip_candidate(db: Session, user: User, other_id: int) -> dict:
    """在推荐里「不感兴趣」：只做排除记录，不通知对方、不产生待回应的匹配。"""
    if other_id == user.id:
        raise BizError(ERR_PARAM, "不能跳过自己")
    a_id, b_id = _pair_key(user.id, other_id)
    pair = db.scalar(
        select(MatchPair).where(MatchPair.user_a_id == a_id, MatchPair.user_b_id == b_id)
    )
    if pair is None:
        pair = MatchPair(user_a_id=a_id, user_b_id=b_id, score=0.0,
                         reason="已在推荐中跳过", status="skipped")
        db.add(pair)
        db.flush()
    else:
        pair.status = "skipped"
    record(db, user.id, "match.skip", f"pair:{pair.id}", f"other={other_id}")
    db.commit()
    return {"pair_id": pair.id, "status": pair.status}


def my_pairs(db: Session, user: User) -> list[dict]:
    rows = db.scalars(
        select(MatchPair)
        .where((MatchPair.user_a_id == user.id) | (MatchPair.user_b_id == user.id))
        .order_by(MatchPair.created_at.desc())
    ).all()
    return [pair_to_dict(db, p, user) for p in rows]


def pair_to_dict(db: Session, pair: MatchPair, viewer: User) -> dict:
    partner_id = pair.user_b_id if viewer.id == pair.user_a_id else pair.user_a_id
    partner = db.get(User, partner_id)
    partner_profile = db.scalar(select(MatchProfile).where(MatchProfile.user_id == partner_id))
    data = {
        "id": pair.id,
        "user_a_id": pair.user_a_id,
        "user_b_id": pair.user_b_id,
        "score": pair.score,
        "reason": pair.reason,
        "status": pair.status,
        "a_agreed": pair.a_agreed,
        "b_agreed": pair.b_agreed,
        "revealed_at": pair.revealed_at.isoformat() if pair.revealed_at else None,
        "partner": {
            "user_id": partner_id,
            "nickname": partner.nickname if partner else "",
            "gender": partner_profile.gender if partner_profile else "",
            "grade": partner_profile.grade if partner_profile else "",
            "interests": (partner_profile.interests if partner_profile else []) or [],
            "intro": partner_profile.intro if partner_profile else "",
        },
        "my_agreed": pair.a_agreed if viewer.id == pair.user_a_id else pair.b_agreed,
        "partner_agreed": pair.b_agreed if viewer.id == pair.user_a_id else pair.a_agreed,
        "partner_contact": None,
    }
    if pair.status == "both_agreed":
        data["partner_contact"] = reveal_contact(db, partner_profile)
    return data


def reveal_contact(db: Session, profile: MatchProfile | None) -> str | None:
    if profile is None or not profile.contact_enc:
        return None
    return aes_decrypt(profile.contact_enc, CONTACT_PURPOSE)


def reveal(db: Session, user: User, pair_id: int) -> dict:
    pair = db.get(MatchPair, pair_id)
    if pair is None:
        raise BizError(ERR_NOT_FOUND, "匹配记录不存在", http_status=404)
    if user.id not in (pair.user_a_id, pair.user_b_id):
        raise BizError(ERR_FORBIDDEN, "无权查看该匹配", http_status=403)
    if pair.status != "both_agreed":
        raise BizError(ERR_MATCH_LOCKED, "双方均同意后才能解密联系方式")

    mine = my_profile(db, user)
    partner_id = pair.user_b_id if user.id == pair.user_a_id else pair.user_a_id
    partner_profile = db.scalar(select(MatchProfile).where(MatchProfile.user_id == partner_id))
    record(db, user.id, "match.reveal", f"pair:{pair.id}", "双向同意后解密联系方式")
    db.commit()
    return {
        "pair_id": pair.id,
        "my_contact": reveal_contact(db, mine),
        "partner_contact": reveal_contact(db, partner_profile),
    }
