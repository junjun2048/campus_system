from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BanIn(BaseModel):
    banned: bool
    reason: str = ""


class CreditIn(BaseModel):
    delta: int
    reason: str = ""


class ReportHandleIn(BaseModel):
    action: str                      # valid / invalid
    note: str = ""
    ban_author: bool = False
    credit_delta: int = 0


class LogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor_id: int | None = None
    action: str
    target: str = ""
    detail: str = ""
    ts: float
    prev_hash: str
    curr_hash: str
    created_at: datetime | None = None


class ChainVerifyOut(BaseModel):
    ok: bool
    total: int
    checked: int | None = None
    broken_at: int | None = None
    reason: str | None = None
    tail_hash: str | None = None


class SectionStatOut(BaseModel):
    section: str
    name: str
    total: int
    published: int
    pending: int
