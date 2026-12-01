from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user, get_user_and_claims
from ..core.errors import ERR_PARAM, BizError
from ..core.security import validate_password_strength
from ..infra.ratelimit import limit
from ..infra.response import ok
from ..schemas.auth import LoginIn, PasswordResetIn, RefreshIn, RegisterIn, VerificationRequestIn
from ..schemas.user import ChangePasswordIn, UserOut
from ..services import auth_service, verification_service

router = APIRouter(prefix="/auth", tags=["鉴权"])


@router.post("/register")
def register(data: RegisterIn, request: Request, db: Session = Depends(get_db)):
    limit(request, "register", max_calls=10, window_seconds=60)
    user = auth_service.register(
        db, data.username, data.password, data.nickname, data.email, data.phone,
    )
    return ok(UserOut.model_validate(user).model_dump(), msg="注册成功")


@router.post("/login")
def login(data: LoginIn, request: Request, user_agent: str = Header(default=""),
          db: Session = Depends(get_db)):
    limit(request, "login", max_calls=20, window_seconds=60)
    user = auth_service.authenticate(db, data.email, data.password)
    tokens = auth_service.issue_tokens(db, user, user_agent)
    tokens["user"] = UserOut.model_validate(user).model_dump()
    return ok(tokens, msg="登录成功")


@router.post("/verification/request")
def request_verification(data: VerificationRequestIn, request: Request,
                         db: Session = Depends(get_db)):
    limit(request, "verification_reset", max_calls=8, window_seconds=60)
    return ok(verification_service.request_code(db, data.email),
              msg="如账号存在，验证码已发送")


@router.post("/password/reset")
def reset_password(data: PasswordResetIn, request: Request, db: Session = Depends(get_db)):
    limit(request, "password_reset", max_calls=8, window_seconds=60)
    validate_password_strength(data.new_password)
    user = verification_service.verify_code(db, data.email, data.code)
    auth_service.reset_password(db, user, data.new_password)
    return ok(None, msg="密码已重置，请使用新密码登录")


@router.post("/refresh")
def refresh(data: RefreshIn, user_agent: str = Header(default=""), db: Session = Depends(get_db)):
    tokens = auth_service.rotate_refresh(db, data.refresh_token, user_agent)
    tokens["user"] = UserOut.model_validate(tokens["user"]).model_dump()
    return ok(tokens, msg="令牌已轮换")


@router.post("/logout")
def logout(data: RefreshIn | None = None,
           ctx=Depends(get_user_and_claims), db: Session = Depends(get_db)):
    user, claims = ctx
    if claims.get("typ") != "access":
        raise BizError(ERR_PARAM, "令牌类型错误")
    auth_service.logout(db, user, claims, data.refresh_token if data else None)
    return ok(None, msg="已退出登录")


@router.get("/me")
def me(user=Depends(get_current_user)):
    return ok(UserOut.model_validate(user).model_dump())


@router.post("/password")
def change_password(data: ChangePasswordIn, user=Depends(get_current_user),
                    db: Session = Depends(get_db)):
    auth_service.change_password(db, user, data.old_password, data.new_password)
    return ok(None, msg="密码已修改，请重新登录")
