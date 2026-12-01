from pydantic import BaseModel, Field


class AdvisorCreateIn(BaseModel):
    name: str = Field(min_length=2, max_length=64)
    college: str = Field(min_length=2, max_length=64)
    department: str = Field(default="", max_length=64)
    title: str = Field(default="", max_length=32)
    research: str = Field(default="", max_length=255)
    homepage: str = Field(default="", max_length=255)


class AdvisorReviewIn(BaseModel):
    rating_guidance: int = Field(ge=1, le=5)     # 学术指导
    rating_relation: int = Field(ge=1, le=5)     # 师生关系
    rating_support: int = Field(ge=1, le=5)      # 补助待遇
    rating_career: int = Field(ge=1, le=5)       # 推荐就业
    content: str = Field(default="", max_length=2000)
    tags: list[str] = Field(default_factory=list)
    stage: str = Field(default="", max_length=16)
    grad_year: str = Field(default="", max_length=16)


class AdvisorReviewActionIn(BaseModel):
    action: str          # approve / reject / remove
    reason: str = ""
