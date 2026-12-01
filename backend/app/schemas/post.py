from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PostCreateIn(BaseModel):
    section: str
    kind: str = ""
    title: str = Field(min_length=2, max_length=120)
    body: str = ""
    images: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    is_anonymous: bool = False
    details: dict = Field(default_factory=dict)     # 分区专有字段


class PostUpdateIn(BaseModel):
    title: str | None = Field(default=None, max_length=120)
    body: str | None = None
    images: list[str] | None = None
    tags: list[str] | None = None


class PostReviewIn(BaseModel):
    action: str                      # approve / reject / remove
    reason: str = ""


class PostAuthorOut(BaseModel):
    id: int | None = None
    nickname: str = ""
    avatar: str | None = None
    is_anonymous: bool = False


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    section: str
    section_name: str = ""
    kind: str = ""
    title: str
    body: str = ""
    images: list = Field(default_factory=list)
    tags: list = Field(default_factory=list)
    is_anonymous: bool = False
    status: str
    reject_reason: str | None = None
    risk_level: str = "none"
    risk_categories: list[str] = Field(default_factory=list)
    risk_terms: list[str] = Field(default_factory=list)
    expires_at: datetime | None = None
    created_at: datetime | None = None
    view_count: int = 0
    like_count: int = 0
    favorite_count: int = 0
    comment_count: int = 0
    hot_score: float = 0.0
    author: PostAuthorOut | None = None
    details: dict = Field(default_factory=dict)
