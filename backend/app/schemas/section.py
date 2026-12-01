from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LostDetailsIn(BaseModel):
    lost_type: str                   # lost / found
    item_name: str = ""
    place: str = ""
    happened_at: datetime | None = None
    keep_days: int = 30              # 默认挂 30 天


class CarpoolDetailsIn(BaseModel):
    direction: str                   # offer / seek
    origin: str = ""
    destination: str = ""
    depart_at: datetime | None = None
    seats_total: int = 1
    price_per_person: float = 0.0
    vehicle: str = ""
    contact: str = Field(default="", max_length=100)


class ActivityDetailsIn(BaseModel):
    activity_type: str               # recruit / promotion / team
    organizer: str = ""
    place: str = ""
    start_at: datetime | None = None
    signup_deadline: datetime | None = None
    quota: int = 0


class AdvisorDetailsIn(BaseModel):
    college: str = ""
    department: str = ""
    academic_title: str = ""
    research: str = ""
    homepage: str = ""


class SignupIn(BaseModel):
    seats: int = 1
    note: str = ""


class CarpoolSignupIn(SignupIn):
    contact: str = Field(default="", max_length=100)


class SignupReviewIn(BaseModel):
    action: str                      # approve / reject


class CarpoolInviteIn(BaseModel):
    target_post_id: int


class MatchProfileIn(BaseModel):
    gender: str
    grade: str = ""
    expect_gender: str
    interests: list[str] = Field(default_factory=list)
    intro: str = ""
    contact: str = ""                # 明文仅在校验后以 AES-GCM 落库


class MatchProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    gender: str
    grade: str = ""
    expect_gender: str
    interests: list = Field(default_factory=list)
    intro: str = ""
    is_active: bool = True
    contact_set: bool = True


class MatchPairOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_a_id: int
    user_b_id: int
    score: float
    reason: str = ""
    status: str
    a_agreed: bool = False
    b_agreed: bool = False
    revealed_at: datetime | None = None
    partner: dict | None = None
    partner_contact: str | None = None      # 仅双方同意后返回


class MatchActionIn(BaseModel):
    action: str                      # agree / reject
