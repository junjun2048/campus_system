"""导师评价分区业务。

导师档案就是 posts 表中 section 为 advisor 的一条帖子，学院等信息存于
advisor_profiles 扩展表；匿名评价挂在帖子编号之下。审核、下架、检索、
统计、通知、浏览、点赞、收藏与留言全部复用帖子体系的既有实现。
"""
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..core.errors import (
    BizError, ERR_DUPLICATE, ERR_FORBIDDEN, ERR_NOT_FOUND, ERR_PARAM, ERR_STATE,
)
from ..core.validators import scan_content_risk
from ..infra.audit import record
from ..models.advisor import (
    ADVISOR_KIND, ADVISOR_SECTION, REVIEW_DIMENSIONS, REVIEW_TAGS, STAGES,
    AdvisorProfile, AdvisorReview,
)
from ..models.post import STATUS_PUBLISHED, Post
from ..models.user import User

SORTS = ("overall", "reviews", "new")


def _notify(db: Session, user_id: int, title: str, body: str = "", link: str = "") -> None:
    from .notification_service import notify
    notify(db, user_id, "advisor", title, body, link)


def _round(value: float | None) -> float:
    return round(float(value or 0), 1)


def _profile_or_404(db: Session, post_id: int) -> AdvisorProfile:
    profile = db.scalar(select(AdvisorProfile).where(AdvisorProfile.post_id == post_id))
    if profile is None:
        raise BizError(ERR_NOT_FOUND, "导师档案不存在", http_status=404)
    return profile


def get_advisor_or_404(db: Session, post_id: int) -> tuple[Post, AdvisorProfile]:
    post = db.get(Post, post_id)
    if post is None or post.section != ADVISOR_SECTION:
        raise BizError(ERR_NOT_FOUND, "导师不存在", http_status=404)
    return post, _profile_or_404(db, post_id)


# ---------------------------------------------------------------- 目录

def list_colleges(db: Session) -> list[dict]:
    rows = db.execute(
        select(AdvisorProfile.college, func.count(AdvisorProfile.id),
               func.coalesce(func.sum(AdvisorProfile.review_count), 0))
        .join(Post, Post.id == AdvisorProfile.post_id)
        .where(Post.status == STATUS_PUBLISHED)
        .group_by(AdvisorProfile.college)
        .order_by(func.count(AdvisorProfile.id).desc())
    ).all()
    return [{"college": c, "advisors": int(n), "reviews": int(r)} for c, n, r in rows if c]


def list_advisors(db: Session, *, college=None, keyword=None, sort="overall",
                  min_score=None, page=1, page_size=12, status=STATUS_PUBLISHED):
    stmt = (select(Post, AdvisorProfile)
            .join(AdvisorProfile, AdvisorProfile.post_id == Post.id)
            .where(Post.section == ADVISOR_SECTION, Post.status == status))
    if college:
        stmt = stmt.where(AdvisorProfile.college == college)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(or_(Post.title.like(like), AdvisorProfile.research.like(like),
                              AdvisorProfile.department.like(like),
                              AdvisorProfile.academic_title.like(like)))
    if min_score is not None:
        stmt = stmt.where(AdvisorProfile.score_overall >= min_score)

    if sort == "reviews":
        stmt = stmt.order_by(AdvisorProfile.review_count.desc(),
                             AdvisorProfile.score_overall.desc())
    elif sort == "new":
        stmt = stmt.order_by(Post.created_at.desc())
    else:
        stmt = stmt.order_by(AdvisorProfile.score_overall.desc(),
                             AdvisorProfile.review_count.desc())

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.execute(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    return rows, total


def create_advisor(db: Session, user: User, data) -> tuple[Post, AdvisorProfile]:
    name = (data.name or "").strip()
    college = (data.college or "").strip()
    if not name or not college:
        raise BizError(ERR_PARAM, "导师姓名与所属学院为必填项")
    if data.title and len(data.title) > 32:
        raise BizError(ERR_PARAM, "职称过长")

    duplicated = db.scalar(
        select(Post.id)
        .join(AdvisorProfile, AdvisorProfile.post_id == Post.id)
        .where(Post.section == ADVISOR_SECTION, Post.title == name,
               AdvisorProfile.college == college)
        .limit(1)
    )
    if duplicated:
        raise BizError(ERR_DUPLICATE, "该学院下已存在同名导师，请直接在其页面提交评价")

    risk = scan_content_risk(f"{name}\n{data.research or ''}")
    post = Post(
        author_id=user.id, section=ADVISOR_SECTION, kind=ADVISOR_KIND,
        title=name, body=(data.research or "").strip(),
        images=[], tags=[], is_anonymous=False, status="pending",
        risk_level=risk["level"],
    )
    db.add(post)
    db.flush()
    profile = AdvisorProfile(
        post_id=post.id, college=college,
        department=(data.department or "").strip()[:64],
        academic_title=(data.title or "").strip()[:32],
        research=(data.research or "").strip()[:255],
        homepage=(data.homepage or "").strip()[:255],
    )
    db.add(profile)
    db.flush()
    record(db, user.id, "advisor.create", f"post:{post.id}", f"{college}/{name}")
    db.commit()
    db.refresh(post)
    db.refresh(profile)
    return post, profile


# ---------------------------------------------------------------- 评价

def _avg(values: list[int]) -> float:
    return round(sum(values) / len(values), 1) if values else 0.0


def recompute_advisor(db: Session, post_id: int) -> None:
    profile = db.scalar(select(AdvisorProfile).where(AdvisorProfile.post_id == post_id))
    if profile is None:
        return
    rows = db.scalars(
        select(AdvisorReview).where(AdvisorReview.post_id == post_id,
                                    AdvisorReview.status == "published")
    ).all()
    if not rows:
        profile.review_count = 0
        profile.score_guidance = profile.score_relation = 0.0
        profile.score_support = profile.score_career = 0.0
        profile.score_overall = 0.0
        return
    profile.review_count = len(rows)
    profile.score_guidance = _avg([r.rating_guidance for r in rows])
    profile.score_relation = _avg([r.rating_relation for r in rows])
    profile.score_support = _avg([r.rating_support for r in rows])
    profile.score_career = _avg([r.rating_career for r in rows])
    profile.score_overall = _round(
        (profile.score_guidance + profile.score_relation
         + profile.score_support + profile.score_career) / 4
    )


def list_reviews(db: Session, post_id: int, page=1, page_size=10, status="published"):
    stmt = (select(AdvisorReview)
            .where(AdvisorReview.post_id == post_id, AdvisorReview.status == status)
            .order_by(AdvisorReview.created_at.desc()))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    return rows, total


def my_review(db: Session, post_id: int, user: User) -> AdvisorReview | None:
    return db.scalar(
        select(AdvisorReview).where(AdvisorReview.post_id == post_id,
                                    AdvisorReview.author_id == user.id)
    )


def _validate_ratings(data) -> None:
    for field in REVIEW_DIMENSIONS:
        value = getattr(data, field, None)
        if value is None or not (1 <= int(value) <= 5):
            raise BizError(ERR_PARAM, f"{REVIEW_DIMENSIONS[field]}评分需为 1-5 星")
    if data.stage and data.stage not in STAGES:
        raise BizError(ERR_PARAM, f"就读阶段需为 {STAGES}")
    bad = [t for t in (data.tags or []) if t not in REVIEW_TAGS]
    if bad:
        raise BizError(ERR_PARAM, f"标签不合法，可选：{'、'.join(REVIEW_TAGS)}")
    if len(data.content or "") > 2000:
        raise BizError(ERR_PARAM, "评价内容不能超过 2000 字")


def submit_review(db: Session, user: User, post_id: int, data) -> AdvisorReview:
    post, _profile = get_advisor_or_404(db, post_id)
    if post.status != STATUS_PUBLISHED:
        raise BizError(ERR_STATE, "导师档案尚未公开，暂不能评价")
    _validate_ratings(data)

    review = my_review(db, post_id, user)
    overall = _round(sum(getattr(data, f) for f in REVIEW_DIMENSIONS) / len(REVIEW_DIMENSIONS))
    if review is None:
        review = AdvisorReview(post_id=post_id, author_id=user.id)
        db.add(review)
    review.rating_guidance = data.rating_guidance
    review.rating_relation = data.rating_relation
    review.rating_support = data.rating_support
    review.rating_career = data.rating_career
    review.score_overall = overall
    review.content = (data.content or "").strip()
    review.tags = list(data.tags or [])
    review.stage = data.stage or ""
    review.grad_year = (data.grad_year or "").strip()[:16]
    review.status = "pending"
    review.reject_reason = None
    db.flush()
    record(db, user.id, "advisor.review_submit", f"post:{post_id}",
           f"overall={overall};status=pending")
    db.commit()
    db.refresh(review)
    return review


def delete_own_review(db: Session, user: User, review_id: int) -> None:
    review = db.get(AdvisorReview, review_id)
    if review is None:
        raise BizError(ERR_NOT_FOUND, "评价不存在", http_status=404)
    if review.author_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只能删除自己的评价", http_status=403)
    was_published = review.status == "published"
    post_id = review.post_id
    db.delete(review)
    db.flush()
    if was_published:
        recompute_advisor(db, post_id)
    record(db, user.id, "advisor.review_delete", f"review:{review_id}", "")
    db.commit()


# ---------------------------------------------------------------- 审核

def pending_reviews(db: Session, page=1, page_size=20, status="pending"):
    stmt = (select(AdvisorReview).where(AdvisorReview.status == status)
            .order_by(AdvisorReview.created_at.asc()))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.limit(page_size).offset(max(0, (page - 1) * page_size))).all()
    return rows, total


def review_advisor(db: Session, admin: User, post_id: int, action: str, reason: str = "") -> Post:
    post, profile = get_advisor_or_404(db, post_id)
    if action == "approve":
        post.status = STATUS_PUBLISHED
        post.reject_reason = None
        _notify(db, post.author_id, "你提交的导师档案已通过审核",
                f"{profile.college} · {post.title} 已公开，其他同学可以开始评价。",
                f"/advisors/{post.id}")
    elif action == "reject":
        post.status = "rejected"
        post.reject_reason = reason or "信息不完整或不符合规范"
        _notify(db, post.author_id, "你提交的导师档案未通过审核",
                f"{profile.college} · {post.title}，{post.reject_reason}", "/advisors")
    else:
        raise BizError(ERR_STATE, "审核动作需为 approve / reject")
    record(db, admin.id, f"advisor.{action}", f"post:{post_id}", reason or "")
    db.commit()
    db.refresh(post)
    return post


def review_review(db: Session, admin: User, review_id: int, action: str,
                  reason: str = "") -> AdvisorReview:
    review = db.get(AdvisorReview, review_id)
    if review is None:
        raise BizError(ERR_NOT_FOUND, "评价不存在", http_status=404)
    was_published = review.status == "published"

    if action == "approve":
        review.status = "published"
        review.reject_reason = None
        _notify(db, review.author_id, "你的导师评价已通过审核",
                "评价已公开，对其他用户匿名展示。", f"/advisors/{review.post_id}")
    elif action == "reject":
        review.status = "rejected"
        review.reject_reason = reason or "内容不符合规范"
        _notify(db, review.author_id, "你的导师评价未通过审核",
                review.reject_reason, f"/advisors/{review.post_id}")
    elif action == "remove":
        review.status = "removed"
        review.reject_reason = reason or "已被管理员下架"
        _notify(db, review.author_id, "你的导师评价已被下架",
                review.reject_reason, f"/advisors/{review.post_id}")
    else:
        raise BizError(ERR_STATE, "审核动作需为 approve / reject / remove")

    if was_published or review.status == "published":
        recompute_advisor(db, review.post_id)
    record(db, admin.id, f"advisor_review.{action}", f"review:{review_id}", reason or "")
    db.commit()
    db.refresh(review)
    return review


# ---------------------------------------------------------------- 序列化与统计

def advisor_to_dict(db: Session, post: Post, profile: AdvisorProfile, viewer: User | None = None,
                    with_reviews: bool = False, page: int = 1, page_size: int = 10) -> dict:
    is_admin = viewer is not None and viewer.role == "admin"
    data = {
        "id": post.id,
        "name": post.title,
        "college": profile.college,
        "department": profile.department,
        "title": profile.academic_title,
        "research": profile.research,
        "homepage": profile.homepage,
        "status": post.status,
        "review_count": profile.review_count,
        "score_overall": _round(profile.score_overall),
        "scores": {
            "学术指导": _round(profile.score_guidance),
            "师生关系": _round(profile.score_relation),
            "补助待遇": _round(profile.score_support),
            "推荐就业": _round(profile.score_career),
        },
        "view_count": post.view_count,
        "like_count": post.like_count,
        "favorite_count": post.favorite_count,
        "comment_count": post.comment_count,
        "created_at": post.created_at.isoformat() if post.created_at else None,
    }
    if is_admin:
        data["reject_reason"] = post.reject_reason
        data["author_id"] = post.author_id
    if viewer is not None:
        mine = my_review(db, post.id, viewer)
        if mine is not None:
            data["my_review"] = review_to_dict(mine, viewer)
    if with_reviews:
        rows, total = list_reviews(db, post.id, page, page_size)
        data["reviews"] = [review_to_dict(r, viewer) for r in rows]
        data["reviews_total"] = total
    return data


def review_to_dict(review: AdvisorReview, viewer: User | None = None) -> dict:
    is_admin = viewer is not None and viewer.role == "admin"
    is_owner = viewer is not None and viewer.id == review.author_id
    data = {
        "id": review.id,
        "advisor_id": review.post_id,      # 兼容旧字段，值即帖子编号
        "post_id": review.post_id,
        "rating_guidance": review.rating_guidance,
        "rating_relation": review.rating_relation,
        "rating_support": review.rating_support,
        "rating_career": review.rating_career,
        "score_overall": _round(review.score_overall),
        "content": review.content,
        "tags": review.tags or [],
        "stage": review.stage,
        "grad_year": review.grad_year,
        "status": review.status,
        "created_at": review.created_at.isoformat() if review.created_at else None,
        "anonymous": not (is_admin or is_owner),
    }
    if is_admin or is_owner:
        data["author_id"] = review.author_id
        data["reject_reason"] = review.reject_reason
    return data


def stats(db: Session) -> dict:
    published = db.scalar(
        select(func.count()).select_from(Post)
        .where(Post.section == ADVISOR_SECTION, Post.status == STATUS_PUBLISHED)
    ) or 0
    colleges = db.scalar(
        select(func.count(func.distinct(AdvisorProfile.college)))
        .join(Post, Post.id == AdvisorProfile.post_id)
        .where(Post.status == STATUS_PUBLISHED)
    ) or 0
    reviews = db.scalar(
        select(func.count()).select_from(AdvisorReview)
        .where(AdvisorReview.status == "published")
    ) or 0
    pending_posts = db.scalar(
        select(func.count()).select_from(Post)
        .where(Post.section == ADVISOR_SECTION, Post.status == "pending")
    ) or 0
    pending_rev = db.scalar(
        select(func.count()).select_from(AdvisorReview)
        .where(AdvisorReview.status == "pending")
    ) or 0
    avg = db.scalar(
        select(func.avg(AdvisorProfile.score_overall))
        .join(Post, Post.id == AdvisorProfile.post_id)
        .where(Post.status == STATUS_PUBLISHED, AdvisorProfile.review_count > 0)
    ) or 0
    return {
        "advisors": int(published),
        "colleges": int(colleges),
        "reviews": int(reviews),
        "pending_advisors": int(pending_posts),
        "pending_reviews": int(pending_rev),
        "average_score": _round(avg),
    }
