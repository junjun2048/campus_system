"""拼车：余座招拼 / 求拼同行。出发时间写入截止时间，人均分摊用价格字段。"""
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base

CARPOOL_DIRECTIONS = ("offer", "seek")     # 余座招拼 / 求拼同行
SIGNUP_STATUS = ("pending", "approved", "rejected", "canceled")


class Carpool(Base, TimestampMixin):
    __tablename__ = "carpools"

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), unique=True, index=True)
    direction: Mapped[str] = mapped_column(String(16), index=True)
    origin: Mapped[str] = mapped_column(String(64), default="")
    destination: Mapped[str] = mapped_column(String(64), default="")
    depart_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)     # 出发时间
    deadline: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)  # 报名截止＝出发时间
    seats_total: Mapped[int] = mapped_column(Integer, default=1)
    seats_taken: Mapped[int] = mapped_column(Integer, default=0)
    price_per_person: Mapped[float] = mapped_column(Float, default=0.0)             # 人均分摊
    vehicle: Mapped[str] = mapped_column(String(32), default="")
    contact_enc: Mapped[str] = mapped_column(Text, default="")


class CarpoolSignup(Base, TimestampMixin):
    __tablename__ = "carpool_signups"
    __table_args__ = (UniqueConstraint("carpool_post_id", "user_id", name="uq_carpool_signup"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    carpool_post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    seats: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    note: Mapped[str] = mapped_column(Text, default="")
    contact_enc: Mapped[str] = mapped_column(Text, default="")
