"""闲置物品交易：唯一带交易语义的分区（预定→同意→线下交接→HMAC 凭证）。"""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base

TRADE_TYPES = ("sell", "buy", "exchange", "borrow")     # 出售/求购/交换/借用
ITEM_STATUS = ("available", "reserved", "dealt", "closed")
DEAL_STATUS = ("reserved", "agreed", "completed", "canceled")


class TradeItem(Base, TimestampMixin):
    """交易分区帖子的一对一扩展信息。"""
    __tablename__ = "trade_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), unique=True, index=True)
    trade_type: Mapped[str] = mapped_column(String(16), index=True)
    price: Mapped[float | None] = mapped_column(Float, nullable=True)     # 仅记账，不做任何线上支付
    condition: Mapped[str] = mapped_column(String(32), default="")
    location: Mapped[str] = mapped_column(String(64), default="")
    status: Mapped[str] = mapped_column(String(16), default="available", index=True)
    deadline: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class TradeDeal(Base, TimestampMixin):
    """一次撮合：预定→卖家同意→线下交接→核验 HMAC 短码完成。"""
    __tablename__ = "trade_deals"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("trade_items.id", ondelete="CASCADE"), index=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    seller_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(16), default="reserved", index=True)
    agree_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    complete_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    handoff_code_hmac: Mapped[str | None] = mapped_column(String(128), nullable=True)   # 仅存 HMAC
    handoff_ticket: Mapped[str | None] = mapped_column(String(128), nullable=True)      # 凭证签名
    code_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    note: Mapped[str] = mapped_column(Text, default="")
