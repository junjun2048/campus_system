from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TradeDetailsIn(BaseModel):
    trade_type: str                  # sell / buy / exchange / borrow
    price: float | None = None
    condition: str = ""
    location: str = ""
    deadline: datetime | None = None


class DealCreateIn(BaseModel):
    item_post_id: int
    note: str = ""


class DealHandoffIn(BaseModel):
    code: str                        # 8 位核验短码


class DealOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    post_id: int
    buyer_id: int
    seller_id: int
    status: str
    agree_at: datetime | None = None
    complete_at: datetime | None = None
    code_verified: bool = False
    note: str = ""
    post_title: str = ""


class HandoffTicketOut(BaseModel):
    deal_id: int
    ticket: str                      # HMAC 凭证
    code: str                        # 一次性展示的核验短码
    hint: str = "请与买家线下交接时提供此 8 位短码，卖家核验后完成交易"


class DealReviewIn(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=255)
