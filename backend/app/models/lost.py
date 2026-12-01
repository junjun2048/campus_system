"""失物招领：寻物启事 / 拾物招领，默认挂 30 天。"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base

LOST_TYPES = ("lost", "found")     # 寻物启事 / 拾物招领


class LostItem(Base, TimestampMixin):
    __tablename__ = "lost_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), unique=True, index=True)
    lost_type: Mapped[str] = mapped_column(String(16), index=True)
    item_name: Mapped[str] = mapped_column(String(64), default="")
    happened_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    place: Mapped[str] = mapped_column(String(64), default="")
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
