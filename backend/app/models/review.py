"""交易完成后的双向互评（为信用分提供正向来源）。"""
from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base


class TradeReview(Base, TimestampMixin):
    __tablename__ = "trade_reviews"
    __table_args__ = (UniqueConstraint("deal_id", "from_user_id", name="uq_deal_reviewer"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    deal_id: Mapped[int] = mapped_column(ForeignKey("trade_deals.id", ondelete="CASCADE"), index=True)
    from_user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    to_user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    rating: Mapped[int] = mapped_column(Integer, default=5)        # 1-5 星
    comment: Mapped[str] = mapped_column(String(255), default="")
