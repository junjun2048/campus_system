"""平台管理：审核、封禁、信用分、评论管理、操作日志与哈希链校验、数据统计。"""
import csv
import io
from datetime import timedelta

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.errors import BizError, ERR_NOT_FOUND, ERR_PARAM
from ..core.security import utcnow_naive
from ..infra.audit import record, verify_chain
from ..models.activity import ActivitySignup
from ..models.carpool import CarpoolSignup
from ..models.match import MatchPair, MatchProfile
from ..models.message import Message
from ..models.post import SECTION_NAMES, SECTIONS, Post
from ..models.report import Report
from ..models.social import Comment, Reaction, ViewLog
from ..models.trade import TradeDeal
from ..models.user import CreditLog, User


def pending_posts(db: Session, page: int = 1, page_size: int = 20):
    from .post_service import list_posts

    return list_posts(db, status="pending", sort="latest", page=page, page_size=page_size)


def list_users(db: Session, page: int = 1, page_size: int = 20, keyword: str | None = None):
    stmt = select(User)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(or_(User.username.like(like), User.nickname.like(like)))
    stmt = stmt.order_by(User.id.desc())
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    items = [{
        "id": u.id, "username": u.username, "nickname": u.nickname, "role": u.role,
        "credit": u.credit, "is_banned": u.is_banned, "banned_reason": u.banned_reason,
        "created_at": u.created_at.isoformat() if u.created_at else None,
    } for u in rows]
    return items, total


def set_ban(db: Session, admin: User, user_id: int, banned: bool, reason: str = "") -> User:
    from .notification_service import notify

    user = db.get(User, user_id)
    if user is None:
        raise BizError(ERR_NOT_FOUND, "用户不存在", http_status=404)
    user.is_banned = banned
    user.banned_reason = reason if banned else None
    record(db, admin.id, "admin.ban" if banned else "admin.unban", f"user:{user_id}", reason)
    if banned:
        notify(db, user_id, "system", "你的账号已被封禁", reason or "违反平台规范，如有疑问请联系管理员")
    else:
        notify(db, user_id, "system", "你的账号已解封", "请继续遵守平台规范")
    db.commit()
    db.refresh(user)
    return user


def adjust_credit(db: Session, admin: User | None, user_id: int, delta: int, reason: str = "") -> User:
    from .notification_service import notify

    user = db.get(User, user_id)
    if user is None:
        raise BizError(ERR_NOT_FOUND, "用户不存在", http_status=404)
    user.credit = max(0, min(200, user.credit + delta))
    db.add(CreditLog(user_id=user_id, delta=delta, reason=reason,
                     operator_id=admin.id if admin else None))
    if delta:
        notify(db, user_id, "system",
               f"信用分{'增加' if delta > 0 else '扣减'} {abs(delta)} 分",
               f"当前信用分 {user.credit}。" + (f"原因：{reason}" if reason else ""))
    if admin is not None:
        record(db, admin.id, "admin.credit", f"user:{user_id}", f"delta={delta};{reason}")
    db.commit()
    db.refresh(user)
    return user


def recover_credit(db: Session, force_days: int | None = None) -> int:
    """长期无违规自动恢复信用分（默认满 30 天 +5，最多恢复到 100）。"""
    from .notification_service import notify

    days = force_days if force_days is not None else settings.CREDIT_RECOVERY_DAYS
    now = utcnow_naive()
    threshold = now - timedelta(days=days)
    rows = db.scalars(
        select(User).where(User.credit < 100, User.is_banned.is_(False))
    ).all()
    count = 0
    for user in rows:
        last = user.credit_recovered_at or user.created_at
        if last is None or last > threshold:
            continue
        user.credit = min(100, user.credit + settings.CREDIT_RECOVERY_AMOUNT)
        user.credit_recovered_at = now
        db.add(CreditLog(user_id=user.id, delta=settings.CREDIT_RECOVERY_AMOUNT,
                         reason=f"连续 {days} 天无违规，信用分自动恢复"))
        notify(db, user.id, "system", "信用分已自动恢复",
               f"+{settings.CREDIT_RECOVERY_AMOUNT}，当前 {user.credit} 分。")
        count += 1
    if count:
        db.commit()
    return count


def export_csv(db: Session, kind: str) -> tuple[str, str]:
    """导出 CSV（带 BOM，Excel 直接打开不乱码）。"""
    buf = io.StringIO()
    writer = csv.writer(buf)
    now = utcnow_naive().strftime("%Y%m%d")

    if kind == "posts":
        writer.writerow(["ID", "分区", "标题", "作者ID", "状态", "风险等级", "浏览", "点赞", "收藏", "评论", "创建时间"])
        rows = db.scalars(select(Post).order_by(Post.id)).all()
        for p in rows:
            writer.writerow([p.id, SECTION_NAMES.get(p.section, p.section), p.title, p.author_id,
                             p.status, p.risk_level, p.view_count, p.like_count,
                             p.favorite_count, p.comment_count,
                             p.created_at.strftime("%Y-%m-%d %H:%M") if p.created_at else ""])
    elif kind == "users":
        writer.writerow(["ID", "用户名", "昵称", "角色", "信用分", "是否封禁", "注册时间"])
        for u in db.scalars(select(User).order_by(User.id)).all():
            writer.writerow([u.id, u.username, u.nickname, u.role, u.credit,
                             "是" if u.is_banned else "否",
                             u.created_at.strftime("%Y-%m-%d %H:%M") if u.created_at else ""])
    elif kind == "reports":
        writer.writerow(["ID", "举报人", "对象类型", "对象ID", "理由", "状态", "处理备注", "时间"])
        for r in db.scalars(select(Report).order_by(Report.id)).all():
            writer.writerow([r.id, r.reporter_id, r.target_type, r.target_id, r.reason,
                             r.status, r.handle_note or "",
                             r.created_at.strftime("%Y-%m-%d %H:%M") if r.created_at else ""])
    elif kind == "logs":
        from ..models.audit import OperationLog
        writer.writerow([
            "ID", "操作者ID", "操作者用户名", "操作者昵称",
            "动作", "目标", "详情", "当前哈希", "时间",
        ])
        logs = db.scalars(select(OperationLog).order_by(OperationLog.id)).all()
        actor_ids = {g.actor_id for g in logs if g.actor_id is not None}
        actors = {
            user.id: user
            for user in db.scalars(select(User).where(User.id.in_(actor_ids))).all()
        } if actor_ids else {}
        for g in logs:
            actor = actors.get(g.actor_id)
            writer.writerow([g.id, g.actor_id or "", actor.username if actor else "系统",
                             actor.nickname if actor else "", g.action, g.target, g.detail, g.curr_hash,
                             g.created_at.strftime("%Y-%m-%d %H:%M") if g.created_at else ""])
    else:
        raise BizError(ERR_PARAM, "导出台账类型需为 posts / users / reports / logs")

    return f"{kind}-{now}.csv", "\ufeff" + buf.getvalue()


def list_comments(db: Session, page: int = 1, page_size: int = 20):
    stmt = select(Comment).order_by(Comment.created_at.desc())
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    result = []
    for c in rows:
        author = db.get(User, c.author_id)
        result.append({
            "id": c.id, "post_id": c.post_id, "body": c.body, "status": c.status,
            "is_anonymous": c.is_anonymous,
            "author": {"id": c.author_id, "nickname": (author.nickname or author.username) if author else ""},
            "created_at": c.created_at.isoformat() if c.created_at else None,
        })
    return result, total


def list_logs(db: Session, page: int = 1, page_size: int = 30, action: str | None = None):
    from ..models.audit import OperationLog

    stmt = select(OperationLog)
    if action:
        stmt = stmt.where(OperationLog.action.like(f"%{action}%"))
    stmt = stmt.order_by(OperationLog.id.desc())
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    actor_ids = {r.actor_id for r in rows if r.actor_id is not None}
    actors = {
        user.id: user
        for user in db.scalars(select(User).where(User.id.in_(actor_ids))).all()
    } if actor_ids else {}
    result = [{
        "id": r.id, "actor_id": r.actor_id,
        "actor": {
            "id": actor.id,
            "username": actor.username,
            "nickname": actor.nickname or actor.username,
            "role": actor.role,
        } if (actor := actors.get(r.actor_id)) else None,
        "action": r.action, "target": r.target,
        "detail": r.detail, "ts": r.ts, "prev_hash": r.prev_hash, "curr_hash": r.curr_hash,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    } for r in rows]
    return result, total


def verify_log_chain(db: Session) -> dict:
    return verify_chain(db)


def dashboard(db: Session) -> dict:
    total_users = db.scalar(select(func.count()).select_from(User)) or 0
    banned_users = db.scalar(select(func.count()).select_from(User).where(User.is_banned.is_(True))) or 0
    total_posts = db.scalar(select(func.count()).select_from(Post)) or 0
    by_status = dict(
        db.execute(select(Post.status, func.count()).group_by(Post.status)).all()
    )
    total_comments = db.scalar(select(func.count()).select_from(Comment)) or 0
    total_messages = db.scalar(select(func.count()).select_from(Message)) or 0
    total_deals = db.scalar(select(func.count()).select_from(TradeDeal)) or 0
    completed_deals = db.scalar(
        select(func.count()).select_from(TradeDeal).where(TradeDeal.status == "completed")
    ) or 0
    pending_reports = db.scalar(
        select(func.count()).select_from(Report).where(Report.status == "pending")
    ) or 0
    total_views = db.scalar(select(func.count()).select_from(ViewLog)) or 0
    total_likes = db.scalar(select(func.count()).select_from(Reaction).where(Reaction.type == "like")) or 0
    return {
        "total_users": total_users,
        "banned_users": banned_users,
        "total_posts": total_posts,
        "posts_published": by_status.get("published", 0),
        "posts_pending": by_status.get("pending", 0),
        "posts_rejected": by_status.get("rejected", 0) + by_status.get("removed", 0),
        "total_comments": total_comments,
        "total_messages": total_messages,
        "total_deals": total_deals,
        "completed_deals": completed_deals,
        "pending_reports": pending_reports,
        "total_views": total_views,
        "total_likes": total_likes,
        "status_breakdown": by_status,
    }


def section_distribution(db: Session) -> list[dict]:
    result = []
    for section in SECTIONS:
        total = db.scalar(select(func.count()).select_from(Post).where(Post.section == section)) or 0
        published = db.scalar(
            select(func.count()).select_from(Post).where(Post.section == section, Post.status == "published")
        ) or 0
        pending = db.scalar(
            select(func.count()).select_from(Post).where(Post.section == section, Post.status == "pending")
        ) or 0
        result.append({"section": section, "name": SECTION_NAMES[section],
                       "total": total, "published": published, "pending": pending})
    return result


def user_growth(db: Session, days: int = 7) -> list[dict]:
    rows = db.execute(
        select(func.strftime("%Y-%m-%d", User.created_at).label("d"), func.count())
        .group_by("d").order_by("d")
    ).all()
    return [{"date": d, "count": c} for d, c in rows if d]


def interaction_stats(db: Session) -> dict:
    from .advisor_service import stats as advisor_stats

    mentor = advisor_stats(db)
    return {
        "carpool_signups": db.scalar(select(func.count()).select_from(CarpoolSignup)) or 0,
        "activity_signups": db.scalar(select(func.count()).select_from(ActivitySignup)) or 0,
        "match_profiles": db.scalar(select(func.count()).select_from(MatchProfile)) or 0,
        "match_pairs": db.scalar(select(func.count()).select_from(MatchPair)) or 0,
        "match_agreed": db.scalar(
            select(func.count()).select_from(MatchPair).where(MatchPair.status == "both_agreed")
        ) or 0,
        "mentors": mentor["advisors"],
        "mentor_reviews": mentor["reviews"],
    }
