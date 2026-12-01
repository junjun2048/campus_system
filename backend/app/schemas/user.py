from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    nickname: str = ""
    email: str | None = None
    phone: str | None = None
    role: str = "student"
    credit: int = 100
    is_banned: bool = False
    avatar: str | None = None
    created_at: datetime | None = None


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nickname: str = ""
    avatar: str | None = None


class UpdateProfileIn(BaseModel):
    nickname: str | None = Field(default=None, max_length=32)
    avatar: str | None = Field(default=None, max_length=255)
    email: str | None = Field(default=None, max_length=128)
    phone: str | None = Field(default=None, max_length=32)


class ChangePasswordIn(BaseModel):
    old_password: str
    new_password: str
