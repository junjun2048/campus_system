from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base

# 六大分区
SECTIONS = ("trade", "lost", "carpool", "activity", "gossip", "match", "advisor")
SECTION_NAMES = {
    "trade": "闲置物品交易",
    "lost": "失物招领",
    "carpool": "拼车",
    "activity": "校园活动",
    "gossip": "校园杂谈",
    "match": "校园恋爱匹配",
    "advisor": "导师评价",
}

# 帖子状态机
STATUS_PENDING = "pending"      # 待审核
STATUS_PUBLISHED = "published"  # 已发布
STATUS_REJECTED = "rejected"    # 已驳回
STATUS_REMOVED = "removed"      # 强制下架
STATUS_CLOSED = "closed"        # 已结束


class Post(Base, TimestampMixin):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    section: Mapped[str] = mapped_column(String(16), index=True)
    kind: Mapped[str] = mapped_column(String(24), default="")
    title: Mapped[str] = mapped_column(String(120))
    body: Mapped[str] = mapped_column(Text, default="")
    images: Mapped[list] = mapped_column(JSON, default=list)      # 本地 static 相对路径
    tags: Mapped[list] = mapped_column(JSON, default=list)
    is_anonymous: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(16), default=STATUS_PENDING, index=True)
    reject_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    risk_level: Mapped[str] = mapped_column(String(16), default="none")   # 联系方式风控
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    like_count: Mapped[int] = mapped_column(Integer, default=0)
    favorite_count: Mapped[int] = mapped_column(Integer, default=0)
    comment_count: Mapped[int] = mapped_column(Integer, default=0)
    hot_score: Mapped[float] = mapped_column(Float, default=0.0, index=True)
