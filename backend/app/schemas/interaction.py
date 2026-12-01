from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CommentIn(BaseModel):
    post_id: int
    body: str = Field(min_length=1, max_length=1000)
    parent_id: int | None = None
    is_anonymous: bool = False


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    parent_id: int | None = None
    body: str
    is_anonymous: bool = False
    status: str = "published"
    created_at: datetime | None = None
    author: dict | None = None


class MessageIn(BaseModel):
    receiver_id: int
    body: str = Field(min_length=1, max_length=2000)


class MessageOut(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    body: str
    read_at: datetime | None = None
    created_at: datetime | None = None


class ConversationOut(BaseModel):
    conv_key: str
    partner: dict | None = None
    last_message: str = ""
    last_at: datetime | None = None
    unread: int = 0


class ReportIn(BaseModel):
    target_type: str                 # post / comment / user
    target_id: int
    reason: str = Field(min_length=2, max_length=500)


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reporter_id: int
    target_type: str
    target_id: int
    reason: str
    status: str
    handle_note: str | None = None
    created_at: datetime | None = None
