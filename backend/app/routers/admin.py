from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_admin_user
from ..infra.response import ok, page
from ..schemas.admin import BanIn, CreditIn, ReportHandleIn
from ..schemas.advisor import AdvisorReviewActionIn
from ..schemas.post import PostReviewIn
from ..services import admin_service, advisor_service, post_service, report_service, social_service

router = APIRouter(prefix="/admin", tags=["平台管理"])


@router.get("/posts/pending")
def pending_posts(page_no: int = Query(1, alias="page"), page_size: int = Query(20, le=100),
                  admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    items, total = admin_service.pending_posts(db, page_no, page_size)
    return ok(page(items, total, page_no, page_size))


@router.post("/posts/{post_id}/review")
def review_post(post_id: int, data: PostReviewIn, admin=Depends(get_admin_user),
                db: Session = Depends(get_db)):
    return ok(post_service.review_post(db, admin, post_id, data.action, data.reason), msg="审核完成")




@router.get("/users")
def list_users(keyword: str | None = None, page_no: int = Query(1, alias="page"),
               page_size: int = Query(20, le=100), admin=Depends(get_admin_user),
               db: Session = Depends(get_db)):
    items, total = admin_service.list_users(db, page_no, page_size, keyword)
    return ok(page(items, total, page_no, page_size))


@router.get("/advisors")
def list_advisors(status: str = "pending", page_no: int = Query(1, alias="page"),
                  page_size: int = Query(20, le=100), admin=Depends(get_admin_user),
                  db: Session = Depends(get_db)):
    """导师档案审核列表（默认待审核）。"""
    rows, total = advisor_service.list_advisors(db, page=page_no, page_size=page_size, status=status)
    items = [advisor_service.advisor_to_dict(db, post, profile, admin) for post, profile in rows]
    return ok(page(items, total, page_no, page_size))


@router.post("/advisors/{advisor_id}/review")
def review_advisor(advisor_id: int, data: AdvisorReviewActionIn, admin=Depends(get_admin_user),
                   db: Session = Depends(get_db)):
    advisor = advisor_service.review_advisor(db, admin, advisor_id, data.action, data.reason)
    post, profile = advisor_service.get_advisor_or_404(db, advisor.id)
    return ok(advisor_service.advisor_to_dict(db, post, profile, admin), msg="审核完成")


@router.get("/advisor-reviews")
def list_advisor_reviews(status: str = "pending", page_no: int = Query(1, alias="page"),
                         page_size: int = Query(20, le=100), admin=Depends(get_admin_user),
                         db: Session = Depends(get_db)):
    """匿名评价审核列表（管理员可见作者，用于处理举报）。"""
    rows, total = advisor_service.pending_reviews(db, page_no, page_size, status)
    items = [advisor_service.review_to_dict(r, admin) for r in rows]
    return ok(page(items, total, page_no, page_size))


@router.post("/advisor-reviews/{review_id}/review")
def review_advisor_review(review_id: int, data: AdvisorReviewActionIn,
                          admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    review = advisor_service.review_review(db, admin, review_id, data.action, data.reason)
    return ok(advisor_service.review_to_dict(review, admin), msg="审核完成")


@router.get("/stats/advisors")
def stats_advisors(admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    return ok(advisor_service.stats(db))


@router.post("/users/{user_id}/ban")
def ban_user(user_id: int, data: BanIn, admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    user = admin_service.set_ban(db, admin, user_id, data.banned, data.reason)
    return ok({"id": user.id, "is_banned": user.is_banned}, msg="已更新封禁状态")


@router.post("/users/{user_id}/credit")
def credit_user(user_id: int, data: CreditIn, admin=Depends(get_admin_user),
                db: Session = Depends(get_db)):
    user = admin_service.adjust_credit(db, admin, user_id, data.delta, data.reason)
    return ok({"id": user.id, "credit": user.credit}, msg="信用分已更新")


@router.get("/reports")
def list_reports(status: str | None = None, page_no: int = Query(1, alias="page"),
                 page_size: int = Query(20, le=100), admin=Depends(get_admin_user),
                 db: Session = Depends(get_db)):
    rows, total = report_service.list_reports(db, status, page_no, page_size)
    items = [{
        "id": r.id, "reporter_id": r.reporter_id, "target_type": r.target_type,
        "target_id": r.target_id, "reason": r.reason, "status": r.status,
        "handle_note": r.handle_note,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    } for r in rows]
    return ok(page(items, total, page_no, page_size))


@router.post("/reports/{report_id}/handle")
def handle_report(report_id: int, data: ReportHandleIn, admin=Depends(get_admin_user),
                  db: Session = Depends(get_db)):
    report = report_service.handle_report(db, admin, report_id, data.action, data.note,
                                          data.ban_author, data.credit_delta)
    return ok({"id": report.id, "status": report.status}, msg="举报已处理")


@router.get("/comments")
def list_comments(page_no: int = Query(1, alias="page"), page_size: int = Query(20, le=100),
                  admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    items, total = admin_service.list_comments(db, page_no, page_size)
    return ok(page(items, total, page_no, page_size))


@router.delete("/comments/{comment_id}")
def delete_comment(comment_id: int, admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    social_service.delete_comment(db, admin, comment_id)
    return ok(None, msg="评论已删除")


@router.get("/export/{kind}")
def export(kind: str, admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    """导出 CSV：kind = posts / users / reports / logs"""
    filename, content = admin_service.export_csv(db, kind)
    return Response(content=content, media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@router.post("/maintenance/run")
def run_maintenance(admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    """手动触发定时任务：到期帖子关闭 + 超时交易释放 + 信用分恢复。"""
    from ..services.post_service import expire_due
    from ..services.trade_service import expire_stale_deals

    return ok({
        "expired_posts": expire_due(db),
        "expired_deals": expire_stale_deals(db),
        "credit_recovered": admin_service.recover_credit(db),
    }, msg="维护任务已执行")


@router.get("/logs")
def list_logs(action: str | None = None, page_no: int = Query(1, alias="page"),
              page_size: int = Query(30, le=200), admin=Depends(get_admin_user),
              db: Session = Depends(get_db)):
    items, total = admin_service.list_logs(db, page_no, page_size, action)
    return ok(page(items, total, page_no, page_size))


@router.get("/logs/verify")
def verify_logs(admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    return ok(admin_service.verify_log_chain(db), msg="哈希链校验完成")


@router.get("/stats/dashboard")
def stats_dashboard(admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    return ok(admin_service.dashboard(db))


@router.get("/stats/sections")
def stats_sections(admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    return ok(admin_service.section_distribution(db))


@router.get("/stats/users")
def stats_users(admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    return ok(admin_service.user_growth(db))


@router.get("/stats/interactions")
def stats_interactions(admin=Depends(get_admin_user), db: Session = Depends(get_db)):
    return ok(admin_service.interaction_stats(db))
