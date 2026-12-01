"""留言、点赞/收藏、浏览。"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.errors import BizError, ERR_FORBIDDEN, ERR_NOT_FOUND, ERR_PARAM
from ..infra.audit import record
from ..models.post import STATUS_PUBLISHED, Post
from ..models.social import REACTION_TYPES, Comment, Reaction
from ..models.user import User
from .post_service import compute_hot, get_post_or_404


def add_comment(db: Session, user: User, post_id: int, body: str,
                parent_id: int | None = None, is_anonymous: bool = False) -> dict:
    post = get_post_or_404(db, post_id)
    if post.section == "advisor":
        raise BizError(ERR_PARAM, "导师帖子请提交匿名评价，不支持普通留言")
    if post.status != STATUS_PUBLISHED:
        raise BizError(ERR_NOT_FOUND, "帖子不可评论", http_status=404)
    if parent_id is not None:
        parent = db.get(Comment, parent_id)
        if parent is None or parent.post_id != post_id:
            raise BizError(ERR_PARAM, "父评论不存在")
        if parent.parent_id is not None:      # 只保留两级：回复二级评论时自动挂到一级
            parent_id = parent.parent_id

    comment = Comment(post_id=post_id, author_id=user.id, parent_id=parent_id,
                      body=body, is_anonymous=bool(is_anonymous))
    db.add(comment)
    post.comment_count += 1
    post.hot_score = compute_hot(post)
    db.flush()

    if post.author_id != user.id:                     # 通知楼主有人留言
        from .notification_service import notify
        notify(db, post.author_id, "comment", "你的帖子有新留言",
               f"{'匿名同学' if is_anonymous else (user.nickname or user.username)}：{body[:60]}",
               f"/post/{post_id}")

    record(db, user.id, "comment.create", f"comment:{comment.id}", f"post={post_id}")
    db.commit()
    db.refresh(comment)
    return comment_to_dict(db, comment, viewer=user)


def list_comments(db: Session, post_id: int, viewer: User | None = None) -> list[dict]:
    post = get_post_or_404(db, post_id)
    if post.section == "advisor":
        return []
    rows = db.scalars(
        select(Comment)
        .where(Comment.post_id == post_id, Comment.status == "published")
        .order_by(Comment.created_at.asc())
    ).all()
    return [comment_to_dict(db, c, viewer=viewer) for c in rows]


def delete_comment(db: Session, user: User, comment_id: int) -> None:
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise BizError(ERR_NOT_FOUND, "评论不存在", http_status=404)
    if comment.author_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只能删除自己的评论", http_status=403)
    comment.status = "removed"
    post = db.get(Post, comment.post_id)
    if post and post.comment_count > 0:
        post.comment_count -= 1
    record(db, user.id, "comment.delete", f"comment:{comment_id}", "")
    db.commit()


def toggle_reaction(db: Session, user: User, post_id: int, rtype: str) -> dict:
    if rtype not in REACTION_TYPES:
        raise BizError(ERR_PARAM, f"互动类型需为 {REACTION_TYPES}")
    post = get_post_or_404(db, post_id)
    existing = db.scalar(
        select(Reaction).where(
            Reaction.post_id == post_id, Reaction.user_id == user.id, Reaction.type == rtype
        )
    )
    if existing:
        db.delete(existing)
        active = False
        if rtype == "like":
            post.like_count = max(0, post.like_count - 1)
        else:
            post.favorite_count = max(0, post.favorite_count - 1)
    else:
        db.add(Reaction(post_id=post_id, user_id=user.id, type=rtype))
        active = True
        if rtype == "like":
            post.like_count += 1
        else:
            post.favorite_count += 1
    post.hot_score = compute_hot(post)
    db.commit()
    return {"type": rtype, "active": active, "post_id": post_id,
            "like_count": post.like_count, "favorite_count": post.favorite_count}


def my_reactions(db: Session, user: User, post_id: int) -> dict:
    rows = db.scalars(
        select(Reaction).where(Reaction.post_id == post_id, Reaction.user_id == user.id)
    ).all()
    types = {r.type for r in rows}
    return {"liked": "like" in types, "favorited": "favorite" in types}


def comment_to_dict(db: Session, comment: Comment, viewer: User | None = None) -> dict:
    is_owner = viewer is not None and viewer.id == comment.author_id
    is_admin = viewer is not None and viewer.role == "admin"
    if comment.is_anonymous and not is_owner and not is_admin:
        author = {"id": None, "nickname": "匿名同学", "avatar": None}
    else:
        u = db.get(User, comment.author_id)
        author = {"id": u.id, "nickname": u.nickname or u.username, "avatar": u.avatar} if u else None
    return {
        "id": comment.id,
        "post_id": comment.post_id,
        "parent_id": comment.parent_id,
        "body": comment.body,
        "is_anonymous": comment.is_anonymous,
        "status": comment.status,
        "created_at": comment.created_at.isoformat() if comment.created_at else None,
        "author": author,
    }
