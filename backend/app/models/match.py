"""校园恋爱匹配：问卷 → 规则打分 → 双向同意后解密联系方式。"""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base

GENDERS = ("male", "female", "other")
MATCH_STATUS = ("pending", "both_agreed", "rejected", "skipped", "expired")


class MatchProfile(Base, TimestampMixin):
    __tablename__ = "match_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    gender: Mapped[str] = mapped_column(String(16))
    grade: Mapped[str] = mapped_column(String(16), default="")
    expect_gender: Mapped[str] = mapped_column(String(16))
    interests: Mapped[list] = mapped_column(JSON, default=list)
    intro: Mapped[str] = mapped_column(Text, default="")
    contact_enc: Mapped[str] = mapped_column(Text)            # AES-256-GCM 密文，双向同意前不可解密
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class MatchPair(Base, TimestampMixin):
    __tablename__ = "match_pairs"
    __table_args__ = (UniqueConstraint("user_a_id", "user_b_id", name="uq_match_pair"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_a_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    user_b_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    score: Mapped[float] = mapped_column(Float, default=0.0)
    reason: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    a_agreed: Mapped[bool] = mapped_column(Boolean, default=False)
    b_agreed: Mapped[bool] = mapped_column(Boolean, default=False)
    revealed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
