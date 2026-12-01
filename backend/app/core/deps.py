"""鉴权依赖：从访问令牌还原当前用户，并做 UA 指纹与吊销表校验。"""
from fastapi import Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .errors import BizError, ERR_UNAUTHORIZED, ERR_FORBIDDEN, ERR_BANNED
from .tokens import decode_token, ua_fingerprint

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
    user_agent: str = Header(default=""),
    db: Session = Depends(get_db),
):
    from ..models.user import User
    from ..models.token import RevokedToken

    if cred is None:
        raise BizError(ERR_UNAUTHORIZED, "缺少访问令牌", http_status=401)

    payload = decode_token(cred.credentials, "access")

    if payload.get("uaf") != ua_fingerprint(user_agent):
        raise BizError(ERR_UNAUTHORIZED, "设备指纹不匹配，请重新登录", http_status=401)

    if db.scalar(select(RevokedToken.id).where(RevokedToken.jti == payload["jti"])):
        raise BizError(ERR_UNAUTHORIZED, "令牌已吊销", http_status=401)

    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise BizError(ERR_UNAUTHORIZED, "用户不存在", http_status=401)
    if user.is_banned:
        raise BizError(ERR_BANNED, f"账号已被封禁：{user.banned_reason or '违规'}", http_status=403)
    return user


def get_optional_user(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
    user_agent: str = Header(default=""),
    db: Session = Depends(get_db),
):
    """匿名可访问接口：有令牌则解析，无令牌返回 None。"""
    if cred is None:
        return None
    try:
        return get_current_user(cred=cred, user_agent=user_agent, db=db)
    except BizError:
        return None


def get_admin_user(user=Depends(get_current_user)):
    if user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "需要管理员权限", http_status=403)
    return user


def get_user_and_claims(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
    user_agent: str = Header(default=""),
    db: Session = Depends(get_db),
):
    """同时返回当前用户与访问令牌声明（登出时需要 jti）。"""
    user = get_current_user(cred=cred, user_agent=user_agent, db=db)
    payload = decode_token(cred.credentials, "access") if cred else {}
    return user, payload
