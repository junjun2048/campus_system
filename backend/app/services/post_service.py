"""帖子（六个分区统一入口）：创建、检索排序、详情、编辑、审核、下架、过期。"""
from datetime import timedelta

from pydantic import ValidationError
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.errors import BizError, ERR_NOT_FOUND, ERR_FORBIDDEN, ERR_PARAM, ERR_STATE
from ..core.security import aes_encrypt, utcnow_naive, to_naive
from ..core.validators import scan_content_risk
from ..infra.audit import record
from ..models.activity import ACTIVITY_TYPES, Activity
from ..models.advisor import ADVISOR_KIND, ADVISOR_SECTION, AdvisorProfile
from ..models.carpool import CARPOOL_DIRECTIONS, Carpool
from ..models.lost import LOST_TYPES, LostItem
from ..models.post import (
    SECTION_NAMES, SECTIONS, STATUS_CLOSED, STATUS_PENDING,
    STATUS_PUBLISHED, STATUS_REJECTED, STATUS_REMOVED, Post,
)
from ..models.trade import TRADE_TYPES, TradeItem
from ..models.user import User
from ..schemas.section import ActivityDetailsIn, AdvisorDetailsIn, CarpoolDetailsIn, LostDetailsIn
from ..schemas.trade import TradeDetailsIn

SORT_OPTIONS = ("latest", "hot", "views", "comments")


# --------------------------------------------------------------------------
# 工具
# --------------------------------------------------------------------------

def _iso(dt):
    return dt.isoformat() if dt else None


def _parse(model_cls, raw):
    try:
        return model_cls(**(raw or {}))
    except ValidationError as exc:
        first = exc.errors()[0]
        raise BizError(ERR_PARAM, f"分区参数错误：{first.get('msg', 'invalid')}")


def compute_hot(post: Post) -> float:
    """热度 = 浏览*1 + 点赞*3 + 收藏*5 + 评论*4，按压贴时间衰减。"""
    now = utcnow_naive()
    created = post.created_at or now
    age_hours = max(0.0, (now - created).total_seconds() / 3600.0)
    base = post.view_count * 1.0 + post.like_count * 3.0 + post.favorite_count * 5.0 + post.comment_count * 4.0
    return round(base / ((age_hours + 2.0) ** 1.5), 6)


# --------------------------------------------------------------------------
# 创建
# --------------------------------------------------------------------------

def _create_trade(db: Session, post: Post, raw: dict) -> None:
    d = _parse(TradeDetailsIn, raw)
    if d.trade_type not in TRADE_TYPES:
        raise BizError(ERR_PARAM, f"交易类型需为 {TRADE_TYPES}")
    db.add(TradeItem(
        post_id=post.id, trade_type=d.trade_type, price=d.price,
        condition=d.condition, location=d.location, deadline=to_naive(d.deadline),
    ))


def _create_lost(db: Session, post: Post, raw: dict) -> None:
    d = _parse(LostDetailsIn, raw)
    if d.lost_type not in LOST_TYPES:
        raise BizError(ERR_PARAM, f"失物类型需为 {LOST_TYPES}")
    keep_days = d.keep_days or settings.LOST_DEFAULT_DAYS
    expires = utcnow_naive() + timedelta(days=keep_days)
    post.expires_at = expires
    db.add(LostItem(
        post_id=post.id, lost_type=d.lost_type, item_name=d.item_name,
        place=d.place, happened_at=to_naive(d.happened_at), expires_at=expires,
    ))


def _create_carpool(db: Session, post: Post, raw: dict) -> None:
    d = _parse(CarpoolDetailsIn, raw)
    if d.direction not in CARPOOL_DIRECTIONS:
        raise BizError(ERR_PARAM, f"拼车类型需为 {CARPOOL_DIRECTIONS}")
    if d.seats_total < 1:
        raise BizError(ERR_PARAM, "余座数至少为 1")
    depart = to_naive(d.depart_at)
    post.expires_at = depart                      # 出发时间即报名截止时间
    db.add(Carpool(
        post_id=post.id, direction=d.direction, origin=d.origin, destination=d.destination,
        depart_at=depart, deadline=depart, seats_total=d.seats_total,
        price_per_person=d.price_per_person, vehicle=d.vehicle,
        contact_enc=aes_encrypt(d.contact.strip(), "carpool-post-contact") if d.contact.strip() else "",
    ))


def _create_activity(db: Session, post: Post, raw: dict) -> None:
    d = _parse(ActivityDetailsIn, raw)
    if d.activity_type not in ACTIVITY_TYPES:
        raise BizError(ERR_PARAM, f"活动类型需为 {ACTIVITY_TYPES}")
    deadline = to_naive(d.signup_deadline)
    post.expires_at = deadline
    db.add(Activity(
        post_id=post.id, activity_type=d.activity_type, organizer=d.organizer,
        place=d.place, start_at=to_naive(d.start_at), signup_deadline=deadline, quota=d.quota,
    ))


def _create_advisor(db: Session, post: Post, raw: dict) -> None:
    d = _parse(AdvisorDetailsIn, raw)
    college = d.college.strip()
    if not college:
        raise BizError(ERR_PARAM, "导师所属学院为必填项")
    duplicated = db.scalar(
        select(AdvisorProfile.id)
        .join(Post, Post.id == AdvisorProfile.post_id)
        .where(
            Post.section == ADVISOR_SECTION,
            Post.title == post.title,
            AdvisorProfile.college == college,
        )
        .limit(1)
    )
    if duplicated:
        raise BizError(ERR_PARAM, "该学院下已存在同名导师，请直接在其帖子中提交评价")
    db.add(AdvisorProfile(
        post_id=post.id,
        college=college[:64],
        department=d.department.strip()[:64],
        academic_title=d.academic_title.strip()[:32],
        research=(d.research or post.body).strip()[:255],
        homepage=d.homepage.strip()[:255],
    ))


SECTION_CREATORS = {
    "trade": _create_trade,
    "lost": _create_lost,
    "carpool": _create_carpool,
    "activity": _create_activity,
    "advisor": _create_advisor,
}


def create_post(db: Session, user: User, data) -> dict:
    if data.section not in SECTIONS:
        raise BizError(ERR_PARAM, f"未知分区，可选：{SECTIONS}")
    risk = scan_content_risk(f"{data.title}\n{data.body}")
    post = Post(
        author_id=user.id,
        section=data.section,
        kind=ADVISOR_KIND if data.section == ADVISOR_SECTION else data.kind,
        title=data.title,
        body=data.body,
        images=list(data.images or []),
        tags=list(data.tags or []),
        is_anonymous=bool(data.is_anonymous) and data.section == "gossip",
        status=STATUS_PENDING,                      # 统一进入待审核
        risk_level=risk["level"],
    )
    db.add(post)
    db.flush()

    creator = SECTION_CREATORS.get(data.section)
    if creator:
        creator(db, post, data.details)

    post.hot_score = compute_hot(post)
    record(db, user.id, "post.create", f"post:{post.id}",
           f"section={post.section};risk={risk['level']}")
    db.commit()
    db.refresh(post)
    return post_to_dict(db, post, viewer=user, owner_view=True)


# --------------------------------------------------------------------------
# 查询
# --------------------------------------------------------------------------

def _base_query(section=None, keyword=None, status=None, *, trade_type=None, price_min=None,
                price_max=None, location=None, activity_type=None, lost_type=None,
                date_from=None, date_to=None, tag=None, college=None):
    """统一列表查询：支持分区内结构化筛选（按需 JOIN 分区扩展表）。"""
    stmt = select(Post)
    if section == "trade" and any(v is not None for v in (trade_type, price_min, price_max, location)):
        stmt = stmt.join(TradeItem, TradeItem.post_id == Post.id)
        if trade_type:
            stmt = stmt.where(TradeItem.trade_type == trade_type)
        if price_min is not None:
            stmt = stmt.where(TradeItem.price >= price_min)
        if price_max is not None:
            stmt = stmt.where(TradeItem.price <= price_max)
        if location:
            stmt = stmt.where(TradeItem.location.like(f"%{location}%"))
    if section == "carpool" and (date_from or date_to):
        stmt = stmt.join(Carpool, Carpool.post_id == Post.id)
        if date_from:
            stmt = stmt.where(Carpool.depart_at >= date_from)
        if date_to:
            stmt = stmt.where(Carpool.depart_at <= date_to)
    if section == "activity" and any(v is not None for v in (activity_type, date_from, date_to)):
        stmt = stmt.join(Activity, Activity.post_id == Post.id)
        if activity_type:
            stmt = stmt.where(Activity.activity_type == activity_type)
        if date_from:
            stmt = stmt.where(Activity.start_at >= date_from)
        if date_to:
            stmt = stmt.where(Activity.start_at <= date_to)
    if section == "lost" and lost_type:
        stmt = stmt.join(LostItem, LostItem.post_id == Post.id)
        stmt = stmt.where(LostItem.lost_type == lost_type)
    if section == "advisor" and college:
        stmt = stmt.join(AdvisorProfile, AdvisorProfile.post_id == Post.id)
        stmt = stmt.where(AdvisorProfile.college == college)
    if section:
        stmt = stmt.where(Post.section == section)
    if status:
        stmt = stmt.where(Post.status == status)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(or_(Post.title.like(like), Post.body.like(like)))
    if tag:
        stmt = stmt.where(Post.tags.like(f'%"{tag}"%'))
    return stmt


def list_posts(db: Session, *, section=None, keyword=None, sort="latest",
               page=1, page_size=10, viewer: User | None = None,
               status=STATUS_PUBLISHED, trade_type=None, price_min=None, price_max=None,
               location=None, activity_type=None, lost_type=None,
               date_from=None, date_to=None, tag=None, college=None) -> tuple[list[dict], int]:
    stmt = _base_query(section, keyword, status, trade_type=trade_type, price_min=price_min,
                       price_max=price_max, location=location, activity_type=activity_type,
                       lost_type=lost_type, date_from=date_from, date_to=date_to, tag=tag,
                       college=college)
    if sort == "hot":
        stmt = stmt.order_by(Post.hot_score.desc(), Post.created_at.desc())
    elif sort == "views":
        stmt = stmt.order_by(Post.view_count.desc(), Post.created_at.desc())
    elif sort == "comments":
        stmt = stmt.order_by(Post.comment_count.desc(), Post.created_at.desc())
    else:
        stmt = stmt.order_by(Post.created_at.desc())

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    return [post_to_dict(db, p, viewer=viewer) for p in rows], total


def get_post_or_404(db: Session, post_id: int) -> Post:
    post = db.get(Post, post_id)
    if post is None:
        raise BizError(ERR_NOT_FOUND, "帖子不存在", http_status=404)
    return post


def view_post(db: Session, post_id: int, viewer: User | None, ip_hash: str = "") -> dict:
    from ..models.social import ViewLog

    post = get_post_or_404(db, post_id)
    if post.status != STATUS_PUBLISHED and (viewer is None or (viewer.id != post.author_id and viewer.role != "admin")):
        raise BizError(ERR_NOT_FOUND, "帖子不可见", http_status=404)

    # 浏览量去重：同一用户（未登录时按 IP 哈希）24 小时内只计一次
    since = utcnow_naive() - timedelta(hours=24)
    conds = [ViewLog.post_id == post.id, ViewLog.created_at >= since]
    conds.append(ViewLog.user_id == viewer.id if viewer else ViewLog.ip_hash == ip_hash)
    seen = db.scalar(select(func.count()).select_from(ViewLog).where(*conds))
    if not seen:
        post.view_count += 1

    post.hot_score = compute_hot(post)
    db.add(ViewLog(post_id=post.id, user_id=viewer.id if viewer else None, ip_hash=ip_hash))
    db.commit()
    db.refresh(post)
    return post_to_dict(db, post, viewer=viewer)


def close_post(db: Session, user: User, post_id: int) -> dict:
    """作者（或管理员）把帖子标记为已结束：失物「已找到/已归还」、拼车满员、活动结束等。"""
    from .notification_service import notify

    post = get_post_or_404(db, post_id)
    if post.author_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只能结束自己的帖子", http_status=403)
    if post.status == STATUS_CLOSED:
        raise BizError(ERR_STATE, "该帖子已结束")
    post.status = STATUS_CLOSED
    if post.section == "trade":
        item = db.scalar(select(TradeItem).where(TradeItem.post_id == post.id))
        if item and item.status == "available":
            item.status = "closed"
    record(db, user.id, "post.close", f"post:{post.id}", "")
    db.commit()
    db.refresh(post)
    return post_to_dict(db, post, viewer=user, owner_view=True)


def update_post(db: Session, user: User, post_id: int, data) -> dict:
    post = get_post_or_404(db, post_id)
    if post.author_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只能编辑自己的帖子", http_status=403)
    payload = data.model_dump(exclude_unset=True)
    for field in ("title", "body", "images", "tags"):
        if field in payload and payload[field] is not None:
            setattr(post, field, payload[field])
    post.risk_level = scan_content_risk(f"{post.title}\n{post.body}")["level"]
    post.status = STATUS_PENDING                 # 编辑后重新送审
    record(db, user.id, "post.update", f"post:{post.id}", "")
    db.commit()
    db.refresh(post)
    return post_to_dict(db, post, viewer=user, owner_view=True)


def delete_post(db: Session, user: User, post_id: int) -> None:
    post = get_post_or_404(db, post_id)
    if post.author_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只能删除自己的帖子", http_status=403)
    record(db, user.id, "post.delete", f"post:{post.id}", f"section={post.section}")
    db.delete(post)
    db.commit()


def review_post(db: Session, admin: User, post_id: int, action: str, reason: str = "") -> dict:
    from .notification_service import notify

    post = get_post_or_404(db, post_id)
    if action == "approve":
        post.status = STATUS_PUBLISHED
        post.reject_reason = None
    elif action == "reject":
        post.status = STATUS_REJECTED
        post.reject_reason = reason or "内容不符合分区规范"
    elif action == "remove":
        post.status = STATUS_REMOVED
        post.reject_reason = reason or "已被管理员强制下架"
    else:
        raise BizError(ERR_STATE, "审核动作需为 approve / reject / remove")
    record(db, admin.id, f"post.{action}", f"post:{post.id}", reason or "")
    texts = {
        "approve": ("你的帖子已通过审核", f"《{post.title}》已发布，现在可以被其他同学看到了。"),
        "reject": ("你的帖子被驳回", f"《{post.title}》未通过审核：{post.reject_reason or '内容不符合分区规范'}。修改后可重新提交。"),
        "remove": ("你的帖子已被下架", f"《{post.title}》已被管理员强制下架：{post.reject_reason or '违反平台规范'}。"),
    }
    title, body = texts[action]
    notify(db, post.author_id, "post", title, body, f"/post/{post.id}")
    db.commit()
    db.refresh(post)
    return post_to_dict(db, post, viewer=admin, owner_view=True)


def expire_due(db: Session) -> int:
    """把到期的已发布帖子自动关闭（超时下架）。"""
    now = utcnow_naive()
    rows = db.scalars(
        select(Post).where(
            Post.status == STATUS_PUBLISHED,
            Post.expires_at.is_not(None),
            Post.expires_at <= now,
        )
    ).all()
    for post in rows:
        post.status = STATUS_CLOSED
    if rows:
        db.commit()
    return len(rows)


# --------------------------------------------------------------------------
# 序列化
# --------------------------------------------------------------------------

def _load_details(db: Session, post: Post) -> dict:
    if post.section == "trade":
        item = db.scalar(select(TradeItem).where(TradeItem.post_id == post.id))
        if item:
            return {"item_id": item.id, "trade_type": item.trade_type, "price": item.price,
                    "condition": item.condition, "location": item.location,
                    "item_status": item.status, "deadline": _iso(item.deadline)}
    elif post.section == "lost":
        item = db.scalar(select(LostItem).where(LostItem.post_id == post.id))
        if item:
            return {"lost_type": item.lost_type, "item_name": item.item_name, "place": item.place,
                    "happened_at": _iso(item.happened_at), "expires_at": _iso(item.expires_at)}
    elif post.section == "carpool":
        c = db.scalar(select(Carpool).where(Carpool.post_id == post.id))
        if c:
            return {"direction": c.direction, "origin": c.origin, "destination": c.destination,
                    "depart_at": _iso(c.depart_at), "deadline": _iso(c.deadline),
                    "seats_total": c.seats_total, "seats_taken": c.seats_taken,
                    "seats_left": max(0, c.seats_total - c.seats_taken),
                    "price_per_person": c.price_per_person, "vehicle": c.vehicle}
    elif post.section == "activity":
        a = db.scalar(select(Activity).where(Activity.post_id == post.id))
        if a:
            return {"activity_type": a.activity_type, "organizer": a.organizer, "place": a.place,
                    "start_at": _iso(a.start_at), "signup_deadline": _iso(a.signup_deadline),
                    "quota": a.quota, "signup_count": a.signup_count,
                    "quota_left": max(0, a.quota - a.signup_count) if a.quota else None}
    elif post.section == ADVISOR_SECTION:
        ap = db.scalar(select(AdvisorProfile).where(AdvisorProfile.post_id == post.id))
        if ap:
            return {"college": ap.college, "department": ap.department,
                    "academic_title": ap.academic_title, "research": ap.research,
                    "homepage": ap.homepage, "review_count": ap.review_count,
                    "score_overall": ap.score_overall,
                    "scores": {
                        "学术指导": ap.score_guidance,
                        "师生关系": ap.score_relation,
                        "补助待遇": ap.score_support,
                        "推荐就业": ap.score_career,
                    }}
    return {}


def _author(db: Session, post: Post, viewer: User | None) -> dict:
    is_owner = viewer is not None and viewer.id == post.author_id
    is_admin = viewer is not None and viewer.role == "admin"
    if post.is_anonymous and not is_owner and not is_admin:
        return {"id": None, "nickname": "匿名同学", "avatar": None, "is_anonymous": True}
    author = db.get(User, post.author_id)
    if author is None:
        return {"id": None, "nickname": "已注销用户", "avatar": None, "is_anonymous": post.is_anonymous}
    return {"id": author.id, "nickname": author.nickname or author.username,
            "avatar": author.avatar, "is_anonymous": post.is_anonymous}


def post_to_dict(db: Session, post: Post, viewer: User | None = None, owner_view: bool = False) -> dict:
    details = _load_details(db, post)
    risk = scan_content_risk(
        "\n".join([
            post.title,
            post.body,
            *[str(value) for value in details.values() if isinstance(value, str)],
        ])
    )
    return {
        "id": post.id,
        "section": post.section,
        "section_name": SECTION_NAMES.get(post.section, post.section),
        "kind": post.kind,
        "title": post.title,
        "body": post.body,
        "images": post.images or [],
        "tags": post.tags or [],
        "is_anonymous": post.is_anonymous,
        "status": post.status,
        "reject_reason": post.reject_reason,
        "risk_level": risk["level"],
        "risk_categories": risk["categories"],
        "risk_terms": risk["terms"],
        "expires_at": _iso(post.expires_at),
        "created_at": _iso(post.created_at),
        "view_count": post.view_count,
        "like_count": post.like_count,
        "favorite_count": post.favorite_count,
        "comment_count": 0 if post.section == ADVISOR_SECTION else post.comment_count,
        "hot_score": post.hot_score,
        "author": _author(db, post, viewer),
        "details": details,
    }
