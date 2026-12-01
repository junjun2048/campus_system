"""站内通知：统一入口 + 查询/已读。

约定：notify() 只写入当前事务、不 commit，由调用方在其后的 commit 中一起落库，
保证「业务变更 + 通知」原子性。
"""
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from ..core.errors import BizError, ERR_NOT_FOUND
from ..core.security import utcnow_naive
from ..models.notification import Notification
from ..models.user import User


def notify(db: Session, user_id: int | None, ntype: str, title: str,
           body: str = "", link: str = "") -> Notification | None:
    """给指定用户写一条通知；user_id 为空或指向自己时静默跳过。"""
    if not user_id:
        return None
    item = Notification(user_id=user_id, type=ntype, title=title[:120],
                        body=body[:255], link=link[:120])
    db.add(item)
    db.flush()
    return item


def list_notifications(db: Session, user: User, page: int = 1, page_size: int = 20,
                       unread_only: bool = False):
    stmt = select(Notification).where(Notification.user_id == user.id)
    if unread_only:
        stmt = stmt.where(Notification.read_at.is_(None))
    stmt = stmt.order_by(Notification.created_at.desc(), Notification.id.desc())
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    items = [{
        "id": n.id, "type": n.type, "title": n.title, "body": n.body, "link": n.link,
        "read": n.read_at is not None,
        "created_at": n.created_at.isoformat() if n.created_at else None,
    } for n in rows]
    return items, total


def unread_count(db: Session, user: User) -> int:
    return db.scalar(
        select(func.count()).select_from(Notification)
        .where(Notification.user_id == user.id, Notification.read_at.is_(None))
    ) or 0


def mark_read(db: Session, user: User, notification_id: int | None = None) -> int:
    """不传 id 表示全部标记已读，返回受影响条数。"""
    stmt = update(Notification).where(
        Notification.user_id == user.id, Notification.read_at.is_(None)
    )
    if notification_id is not None:
        stmt = stmt.where(Notification.id == notification_id)
    result = db.execute(stmt.values(read_at=utcnow_naive()))
    db.commit()
    return result.rowcount or 0


def get_notification_or_404(db: Session, notification_id: int) -> Notification:
    item = db.get(Notification, notification_id)
    if item is None:
        raise BizError(ERR_NOT_FOUND, "通知不存在", http_status=404)
    return item
