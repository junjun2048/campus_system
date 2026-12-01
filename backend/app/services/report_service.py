"""举报：提交、列表、管理员核验。"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..core.errors import BizError, ERR_NOT_FOUND, ERR_PARAM, ERR_STATE
from ..infra.audit import record
from ..models.report import REPORT_TYPES, Report
from ..models.user import User


def create_report(db: Session, user: User, target_type: str, target_id: int, reason: str) -> Report:
    if target_type not in REPORT_TYPES:
        raise BizError(ERR_PARAM, f"举报对象类型需为 {REPORT_TYPES}")
    report = Report(reporter_id=user.id, target_type=target_type, target_id=target_id, reason=reason)
    db.add(report)
    db.flush()
    record(db, user.id, "report.create", f"report:{report.id}", f"{target_type}:{target_id}")
    db.commit()
    db.refresh(report)
    return report


def list_reports(db: Session, status: str | None = None, page: int = 1, page_size: int = 20):
    stmt = select(Report)
    if status:
        stmt = stmt.where(Report.status == status)
    stmt = stmt.order_by(Report.created_at.desc())
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    return rows, total


def handle_report(db: Session, admin: User, report_id: int, action: str,
                  note: str = "", ban_author: bool = False, credit_delta: int = 0) -> Report:
    report = db.get(Report, report_id)
    if report is None:
        raise BizError(ERR_NOT_FOUND, "举报不存在", http_status=404)
    if action not in ("valid", "invalid"):
        raise BizError(ERR_STATE, "处理结果需为 valid / invalid")
    report.status = action
    report.handle_note = note
    report.handled_by = admin.id
    record(db, admin.id, f"report.{action}", f"report:{report_id}", note)
    result_text = "举报成立，我们已对相关内容进行处理。" if action == "valid" else "经核验，该举报未成立。"
    from .notification_service import notify
    notify(db, report.reporter_id, "report", "你的举报已处理",
           f"{result_text}{('备注：' + note) if note else ''}", "")

    if action == "valid" and (ban_author or credit_delta):
        from ..models.post import Post
        from .admin_service import adjust_credit, set_ban

        target_user_id = None
        if report.target_type == "post":
            post = db.get(Post, report.target_id)
            target_user_id = post.author_id if post else None
        elif report.target_type == "user":
            target_user_id = report.target_id
        if target_user_id:
            if credit_delta:
                adjust_credit(db, admin, target_user_id, -abs(credit_delta), f"举报核验：{note}")
            if ban_author:
                set_ban(db, admin, target_user_id, True, note or "举报核验成立")
    db.commit()
    db.refresh(report)
    return report
