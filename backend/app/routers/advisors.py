from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user, get_optional_user
from ..infra.ratelimit import limit
from ..infra.response import ok, page
from ..models.advisor import REVIEW_DIMENSIONS, REVIEW_TAGS, STAGES
from ..schemas.advisor import AdvisorCreateIn, AdvisorReviewIn
from ..services import advisor_service

router = APIRouter(prefix="/advisors", tags=["分区七·导师评价"])


@router.get("/meta")
def meta():
    """维度、标签与就读阶段的取值，供前端表单使用。"""
    return ok({
        "dimensions": [{"field": k, "label": v} for k, v in REVIEW_DIMENSIONS.items()],
        "tags": list(REVIEW_TAGS),
        "stages": list(STAGES),
    })


@router.get("/colleges")
def colleges(db: Session = Depends(get_db)):
    """学院列表与导师数量，用于筛选。"""
    return ok(advisor_service.list_colleges(db))


@router.get("")
def list_advisors(college: str | None = None, keyword: str | None = None,
                  sort: str = "overall", min_score: float | None = None,
                  page_no: int = Query(1, alias="page"), page_size: int = Query(12, le=50),
                  db: Session = Depends(get_db)):
    rows, total = advisor_service.list_advisors(
        db, college=college, keyword=keyword, sort=sort, min_score=min_score,
        page=page_no, page_size=page_size)
    items = [advisor_service.advisor_to_dict(db, post, profile) for post, profile in rows]
    return ok(page(items, total, page_no, page_size))


@router.post("")
def create_advisor(data: AdvisorCreateIn, request: Request, user=Depends(get_current_user),
                   db: Session = Depends(get_db)):
    """提交新的导师档案（需管理员审核后公开）。"""
    limit(request, "advisor_create", max_calls=10, window_seconds=600)
    post, profile = advisor_service.create_advisor(db, user, data)
    return ok(advisor_service.advisor_to_dict(db, post, profile, user),
              msg="已提交，等待管理员审核")


@router.get("/{advisor_id}")
def advisor_detail(advisor_id: int, page_no: int = Query(1, alias="page"),
                   page_size: int = Query(10, le=50),
                   viewer=Depends(get_optional_user), db: Session = Depends(get_db)):
    post, profile = advisor_service.get_advisor_or_404(db, advisor_id)
    if post.status != "published" and not (viewer and viewer.role == "admin"):
        from ..core.errors import BizError, ERR_NOT_FOUND
        raise BizError(ERR_NOT_FOUND, "导师不存在", http_status=404)
    return ok(advisor_service.advisor_to_dict(db, post, profile, viewer,
                                             with_reviews=True, page=page_no, page_size=page_size))


@router.get("/{advisor_id}/reviews")
def advisor_reviews(advisor_id: int, page_no: int = Query(1, alias="page"),
                    page_size: int = Query(10, le=50),
                    viewer=Depends(get_optional_user), db: Session = Depends(get_db)):
    rows, total = advisor_service.list_reviews(db, advisor_id, page_no, page_size)
    items = [advisor_service.review_to_dict(r, viewer) for r in rows]
    return ok(page(items, total, page_no, page_size))


@router.get("/{advisor_id}/my-review")
def my_review(advisor_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    review = advisor_service.my_review(db, advisor_id, user)
    return ok(advisor_service.review_to_dict(review, user) if review else None)


@router.post("/{advisor_id}/reviews")
def submit_review(advisor_id: int, data: AdvisorReviewIn, request: Request,
                  user=Depends(get_current_user), db: Session = Depends(get_db)):
    """提交或更新我的匿名评价（同一导师每人一条，需审核）。"""
    limit(request, "advisor_review", max_calls=12, window_seconds=600)
    review = advisor_service.submit_review(db, user, advisor_id, data)
    return ok(advisor_service.review_to_dict(review, user), msg="评价已提交，等待管理员审核")


@router.delete("/reviews/{review_id}")
def delete_review(review_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    advisor_service.delete_own_review(db, user, review_id)
    return ok(None, msg="评价已删除")
