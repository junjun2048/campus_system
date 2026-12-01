"""站内消息：正文使用 AES-256-GCM 加密存储。"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base


class Message(Base, TimestampMixin):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    receiver_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    conv_key: Mapped[str] = mapped_column(String(48), index=True)    # 双方 id 排序后拼接
    body_enc: Mapped[str] = mapped_column(Text)                      # 密文（base64）
    read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
