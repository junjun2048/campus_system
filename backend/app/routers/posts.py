from datetime import datetime

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_admin_user, get_current_user, get_optional_user
from ..core.errors import BizError, ERR_FORBIDDEN
from ..core.security import sha256_hex, to_naive
from ..infra.ratelimit import limit
from ..infra.response import ok, page
from ..models.advisor import REVIEW_DIMENSIONS, REVIEW_TAGS, STAGES
from ..models.post import SECTION_NAMES, SECTIONS
from ..schemas.advisor import AdvisorReviewIn
from ..schemas.post import PostCreateIn, PostReviewIn, PostUpdateIn
from ..services import advisor_service, post_service, social_service

router = APIRouter(prefix="/posts", tags=["帖子（六分区）"])


@router.get("/sections")
def sections():
    return ok([{"section": s, "name": SECTION_NAMES[s]} for s in SECTIONS])


@router.get("/advisor/meta")
def advisor_meta():
    return ok({
        "dimensions": [{"field": k, "label": v} for k, v in REVIEW_DIMENSIONS.items()],
        "tags": list(REVIEW_TAGS),
        "stages": list(STAGES),
    })


@router.get("/advisor/colleges")
def advisor_colleges(db: Session = Depends(get_db)):
    return ok(advisor_service.list_colleges(db))


@router.get("")
def list_posts(section: str | None = None, keyword: str | None = None, sort: str = "latest",
               page_no: int = Query(1, alias="page"), page_size: int = Query(10, le=50),
               trade_type: str | None = None, price_min: float | None = None,
               price_max: float | None = None, location: str | None = None,
               activity_type: str | None = None, lost_type: str | None = None,
               date_from: datetime | None = None, date_to: datetime | None = None,
               tag: str | None = None, college: str | None = None,
               viewer=Depends(get_optional_user), db: Session = Depends(get_db)):
    items, total = post_service.list_posts(
        db, section=section, keyword=keyword, sort=sort,
        page=page_no, page_size=page_size, viewer=viewer,
        trade_type=trade_type, price_min=price_min, price_max=price_max, location=location,
        activity_type=activity_type, lost_type=lost_type,
        date_from=to_naive(date_from), date_to=to_naive(date_to), tag=tag, college=college,
    )
    return ok(page(items, total, page_no, page_size))


@router.post("")
def create_post(data: PostCreateIn, request: Request, user=Depends(get_current_user),
                db: Session = Depends(get_db)):
    limit(request, "post_create", max_calls=30, window_seconds=300)
    post = post_service.create_post(db, user, data)
    return ok(post, msg="已提交，等待管理员审核")


@router.get("/{post_id}")
def post_detail(post_id: int, request: Request, viewer=Depends(get_optional_user),
                db: Session = Depends(get_db)):
    ip_hash = sha256_hex(request.client.host if request.client else "unknown")
    return ok(post_service.view_post(db, post_id, viewer, ip_hash))


@router.put("/{post_id}")
def update_post(post_id: int, data: PostUpdateIn, user=Depends(get_current_user),
                db: Session = Depends(get_db)):
    return ok(post_service.update_post(db, user, post_id, data), msg="已更新并重新送审")


@router.delete("/{post_id}")
def delete_post(post_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    post_service.delete_post(db, user, post_id)
    return ok(None, msg="已删除")


@router.post("/{post_id}/close")
def close_post(post_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    """作者结束帖子：失物「已找到/已归还」、拼车/活动结束等。"""
    return ok(post_service.close_post(db, user, post_id), msg="已标记为结束")


@router.get("/{post_id}/related")
def related_posts(post_id: int, limit: int = 5, db: Session = Depends(get_db)):
    """跨帖撮合：求购↔出售、失物↔招领、同路线拼车。"""
    from ..services import matching_service

    post = post_service.get_post_or_404(db, post_id)
    return ok(matching_service.related_posts(db, post, limit))


@router.get("/{post_id}/advisor-reviews")
def advisor_reviews(post_id: int, page_no: int = Query(1, alias="page"),
                    page_size: int = Query(10, le=50),
                    viewer=Depends(get_optional_user), db: Session = Depends(get_db)):
    post, _profile = advisor_service.get_advisor_or_404(db, post_id)
    if post.status != "published" and not (viewer and viewer.role == "admin"):
        raise BizError(4040, "导师帖子不可见", http_status=404)
    rows, total = advisor_service.list_reviews(db, post_id, page_no, page_size)
    return ok(page(
        [advisor_service.review_to_dict(row, viewer) for row in rows],
        total,
        page_no,
        page_size,
    ))


@router.get("/{post_id}/advisor-review/mine")
def my_advisor_review(post_id: int, user=Depends(get_current_user),
                      db: Session = Depends(get_db)):
    advisor_service.get_advisor_or_404(db, post_id)
    review = advisor_service.my_review(db, post_id, user)
    return ok(advisor_service.review_to_dict(review, user) if review else None)


@router.post("/{post_id}/advisor-reviews")
def submit_advisor_review(post_id: int, data: AdvisorReviewIn, request: Request,
                          user=Depends(get_current_user), db: Session = Depends(get_db)):
    limit(request, "advisor_review", max_calls=12, window_seconds=600)
    review = advisor_service.submit_review(db, user, post_id, data)
    return ok(advisor_service.review_to_dict(review, user), msg="评价已提交，等待管理员审核")


@router.delete("/advisor-reviews/{review_id}")
def delete_advisor_review(review_id: int, user=Depends(get_current_user),
                          db: Session = Depends(get_db)):
    advisor_service.delete_own_review(db, user, review_id)
    return ok(None, msg="评价已删除")


@router.post("/{post_id}/review")
def review_post(post_id: int, data: PostReviewIn, admin=Depends(get_admin_user),
                db: Session = Depends(get_db)):
    return ok(post_service.review_post(db, admin, post_id, data.action, data.reason))


@router.post("/{post_id}/reactions/{rtype}")
def react(post_id: int, rtype: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(social_service.toggle_reaction(db, user, post_id, rtype))


@router.get("/{post_id}/me-reactions")
def my_reactions(post_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(social_service.my_reactions(db, user, post_id))
