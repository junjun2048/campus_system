"""校园活动：社团招新 / 活动宣传 / 组队报名，支持报名与海报图。"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base

ACTIVITY_TYPES = ("recruit", "promotion", "team")   # 招新/宣传/组队
SIGNUP_STATUS = ("pending", "approved", "rejected", "canceled")


class Activity(Base, TimestampMixin):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), unique=True, index=True)
    activity_type: Mapped[str] = mapped_column(String(16), index=True)
    organizer: Mapped[str] = mapped_column(String(64), default="")
    place: Mapped[str] = mapped_column(String(64), default="")
    start_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    signup_deadline: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
    quota: Mapped[int] = mapped_column(Integer, default=0)       # 0 表示不限
    signup_count: Mapped[int] = mapped_column(Integer, default=0)


class ActivitySignup(Base, TimestampMixin):
    __tablename__ = "activity_signups"
    __table_args__ = (UniqueConstraint("activity_post_id", "user_id", name="uq_activity_signup"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    activity_post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    note: Mapped[str] = mapped_column(Text, default="")
