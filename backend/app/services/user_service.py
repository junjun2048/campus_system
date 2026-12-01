"""个人中心：资料、我的帖子、我的收藏、我的报名与统计。"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..core.errors import BizError, ERR_CONFLICT, ERR_NOT_FOUND, ERR_PARAM
from ..infra.audit import record
from ..infra.verification_delivery import normalize_identifier
from ..models.activity import ActivitySignup, Activity
from ..models.carpool import CarpoolSignup, Carpool
from ..models.post import Post
from ..models.social import Reaction
from ..models.token import RefreshToken
from ..models.user import User


def update_profile(db: Session, user: User, data) -> User:
    payload = data.model_dump(exclude_unset=True)
    for field in ("nickname", "avatar"):
        if field in payload and payload[field] is not None:
            setattr(user, field, payload[field])
    for field in ("email", "phone"):
        if field not in payload or payload[field] is None:
            continue
        channel, value = normalize_identifier(payload[field])
        if channel != field:
            raise BizError(ERR_PARAM, "邮箱或手机号格式不正确")
        column = User.email if field == "email" else User.phone
        duplicated = db.scalar(select(User.id).where(column == value, User.id != user.id))
        if duplicated:
            raise BizError(ERR_CONFLICT, "邮箱或手机号已被其他账号绑定")
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


def get_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise BizError(ERR_NOT_FOUND, "用户不存在", http_status=404)
    return user


def _page(db, stmt, page: int, page_size: int):
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = db.scalars(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    return rows, total or 0


def my_posts(db: Session, user: User, page: int, page_size: int):
    from .post_service import post_to_dict

    stmt = select(Post).where(Post.author_id == user.id).order_by(Post.created_at.desc())
    rows, total = _page(db, stmt, page, page_size)
    return [post_to_dict(db, p, viewer=user) for p in rows], total


def my_favorites(db: Session, user: User, page: int, page_size: int):
    from .post_service import post_to_dict

    stmt = (
        select(Post)
        .join(Reaction, Reaction.post_id == Post.id)
        .where(Reaction.user_id == user.id, Reaction.type == "favorite")
        .order_by(Reaction.created_at.desc())
    )
    rows, total = _page(db, stmt, page, page_size)
    return [post_to_dict(db, p, viewer=user) for p in rows], total


def my_signups(db: Session, user: User) -> dict:
    carpools = db.execute(
        select(CarpoolSignup, Post.title)
        .join(Post, Post.id == CarpoolSignup.carpool_post_id)
        .where(CarpoolSignup.user_id == user.id)
        .order_by(CarpoolSignup.created_at.desc())
    ).all()
    activities = db.execute(
        select(ActivitySignup, Post.title)
        .join(Post, Post.id == ActivitySignup.activity_post_id)
        .where(ActivitySignup.user_id == user.id)
        .order_by(ActivitySignup.created_at.desc())
    ).all()
    return {
        "carpools": [
            {"id": s.id, "post_id": s.carpool_post_id, "title": title, "seats": s.seats,
             "status": s.status, "note": s.note}
            for s, title in carpools
        ],
        "activities": [
            {"id": s.id, "post_id": s.activity_post_id, "title": title,
             "status": s.status, "note": s.note}
            for s, title in activities
        ],
    }


def my_stats(db: Session, user: User) -> dict:
    posts = db.scalar(select(func.count()).select_from(Post).where(Post.author_id == user.id)) or 0
    published = db.scalar(
        select(func.count()).select_from(Post).where(Post.author_id == user.id, Post.status == "published")
    ) or 0
    likes = db.scalar(
        select(func.coalesce(func.sum(Post.like_count), 0)).where(Post.author_id == user.id)
    ) or 0
    views = db.scalar(
        select(func.coalesce(func.sum(Post.view_count), 0)).where(Post.author_id == user.id)
    ) or 0
    favorites = db.scalar(
        select(func.count()).select_from(Reaction).where(Reaction.user_id == user.id, Reaction.type == "favorite")
    ) or 0
    return {
        "credit": user.credit,
        "posts": posts,
        "published": published,
        "likes_received": int(likes),
        "views_received": int(views),
        "favorites": favorites,
    }


def reviews_received(db: Session, user: User) -> dict:
    """我收到的交易评价（来自互评体系）。"""
    from .trade_service import list_reviews

    rows = list_reviews(db, user.id)
    avg = round(sum(r["rating"] for r in rows) / len(rows), 2) if rows else None
    return {"items": rows, "count": len(rows), "average": avg}


def deactivate_account(db: Session, user: User, password: str) -> None:
    """注销账号：清除个人敏感信息、随机化密码、吊销全部刷新令牌（不可登录）。"""
    import secrets

    from ..core.errors import ERR_UNAUTHORIZED
    from ..core.security import hash_password, verify_password

    ok, _ = verify_password(password, user.password_hash)
    if not ok:
        raise BizError(ERR_UNAUTHORIZED, "密码不正确，无法注销", http_status=401)

    user.email = None
    user.phone = None
    user.avatar = None
    user.nickname = "已注销用户"
    user.username = f"deleted_{user.id}"
    user.password_hash = hash_password(secrets.token_urlsafe(32))
    user.is_banned = True
    user.banned_reason = "账号已注销"
    db.query(RefreshToken).filter(RefreshToken.user_id == user.id).update({"revoked": True})
    record(db, None, "user.deactivate", f"user:{user.id}", "用户自主注销账号")
    db.commit()
