from pydantic import BaseModel, Field

from .user import UserOut


class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=1, max_length=128)
    nickname: str | None = Field(default=None, max_length=32)
    email: str = Field(min_length=3, max_length=128)
    phone: str | None = Field(default=None, max_length=32)


class LoginIn(BaseModel):
    email: str = Field(min_length=3, max_length=128)
    password: str = Field(min_length=1, max_length=128)


class VerificationRequestIn(BaseModel):
    email: str = Field(min_length=3, max_length=128)


class PasswordResetIn(BaseModel):
    email: str = Field(min_length=3, max_length=128)
    code: str = Field(min_length=6, max_length=6)
    new_password: str


class RefreshIn(BaseModel):
    refresh_token: str


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int
    user: UserOut
