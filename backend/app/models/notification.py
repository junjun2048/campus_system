"""站内通知：审核结果、报名结果、交易状态、匹配、举报结果等。"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base

NOTIFY_TYPES = ("post", "signup", "trade", "match", "report", "system", "comment", "advisor")


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    type: Mapped[str] = mapped_column(String(32), index=True)
    title: Mapped[str] = mapped_column(String(120))
    body: Mapped[str] = mapped_column(String(255), default="")
    link: Mapped[str] = mapped_column(String(120), default="")     # 前端路由，如 /post/12
    read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
