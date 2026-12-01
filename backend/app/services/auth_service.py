"""注册、登录（含无感升级）、双令牌签发/轮换/吊销。"""
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.errors import BizError, ERR_CONFLICT, ERR_UNAUTHORIZED, ERR_BANNED, ERR_PARAM
from ..core.security import hash_password, utcnow_naive, validate_password_strength, verify_password
from ..core.tokens import create_access_token, create_refresh_token, decode_token, ua_fingerprint
from ..core.validators import validate_username
from ..infra.audit import record
from ..models.token import RefreshToken, RevokedToken
from ..models.user import User
from ..infra.verification_delivery import normalize_identifier


def get_by_username(db: Session, username: str) -> User | None:
    return db.scalar(select(User).where(User.username == username))


def register(db: Session, username: str, password: str, nickname: str | None = None,
             email: str | None = None, phone: str | None = None) -> User:
    validate_username(username)
    validate_password_strength(password)
    if not (email or "").strip():
        raise BizError(ERR_PARAM, "注册必须填写邮箱")
    if get_by_username(db, username):
        raise BizError(ERR_CONFLICT, "用户名已被占用")
    normalized_email = None
    normalized_phone = None
    if email:
        channel, normalized_email = normalize_identifier(email)
        if channel != "email":
            raise BizError(ERR_PARAM, "邮箱格式不正确")
        if db.scalar(select(User.id).where(User.email == normalized_email)):
            raise BizError(ERR_CONFLICT, "邮箱已被绑定")
    if phone:
        channel, normalized_phone = normalize_identifier(phone)
        if channel != "phone":
            raise BizError(ERR_PARAM, "手机号格式不正确")
        if db.scalar(select(User.id).where(User.phone == normalized_phone)):
            raise BizError(ERR_CONFLICT, "手机号已被绑定")
    user = User(
        username=username,
        nickname=nickname or username,
        password_hash=hash_password(password),
        email=normalized_email,
        phone=normalized_phone,
    )
    db.add(user)
    db.flush()
    record(db, user.id, "user.register", f"user:{user.id}", f"username={user.username}")
    db.commit()
    db.refresh(user)
    return user


def get_by_email(db: Session, email: str) -> User | None:
    value = (email or "").strip()
    if not value:
        return None
    try:
        channel, target = normalize_identifier(value)
    except BizError:
        return None
    if channel != "email":
        return None
    return db.scalar(select(User).where(User.email == target))


def authenticate(db: Session, email: str, password: str) -> User:
    user = get_by_email(db, email)
    if user is None:
        raise BizError(ERR_UNAUTHORIZED, "账号或密码错误", http_status=401)

    ok, needs_upgrade = verify_password(password, user.password_hash)
    if not ok:
        raise BizError(ERR_UNAUTHORIZED, "账号或密码错误", http_status=401)

    if needs_upgrade:                       # 历史方案哈希，登录成功后无感升级
        user.password_hash = hash_password(password)

    if user.is_banned:
        raise BizError(ERR_BANNED, f"账号已被封禁：{user.banned_reason or '违规'}", http_status=403)

    user.last_login_at = utcnow_naive()
    record(db, user.id, "user.login", f"user:{user.id}",
           "密码方案已升级" if needs_upgrade else "登录成功")
    db.commit()
    db.refresh(user)
    return user


def _exp_naive(claims: dict) -> datetime:
    return datetime.fromtimestamp(claims["exp"], tz=timezone.utc).replace(tzinfo=None)


def _token_payload(access: str, refresh: str) -> dict:
    return {
        "access_token": access,
        "refresh_token": refresh,
        "token_type": "Bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MIN * 60,
    }


def issue_tokens(db: Session, user: User, user_agent: str) -> dict:
    access = create_access_token(user.id, user_agent)
    refresh, claims = create_refresh_token(user.id, user_agent)
    db.add(RefreshToken(jti=claims["jti"], user_id=user.id, ua_fp=claims["uaf"],
                        expires_at=_exp_naive(claims)))
    db.commit()
    return {**_token_payload(access, refresh), "user": user}


def rotate_refresh(db: Session, refresh_token: str, user_agent: str) -> dict:
    claims = decode_token(refresh_token, "refresh")
    if claims["uaf"] != ua_fingerprint(user_agent):
        raise BizError(ERR_UNAUTHORIZED, "设备指纹不匹配，请重新登录", http_status=401)

    rec = db.scalar(select(RefreshToken).where(RefreshToken.jti == claims["jti"]))
    if rec is None or rec.revoked:
        # 已被使用/未知 → 视为重放，吊销该用户全部刷新令牌
        db.query(RefreshToken).filter(RefreshToken.user_id == int(claims["sub"])).update({"revoked": True})
        db.commit()
        raise BizError(ERR_UNAUTHORIZED, "刷新令牌无效或已被使用，请重新登录", http_status=401)

    user = db.get(User, int(claims["sub"]))
    if user is None:
        raise BizError(ERR_UNAUTHORIZED, "用户不存在", http_status=401)
    if user.is_banned:
        raise BizError(ERR_BANNED, "账号已被封禁", http_status=403)

    rec.revoked = True
    access = create_access_token(user.id, user_agent)
    refresh, new_claims = create_refresh_token(user.id, user_agent)
    rec.rotated_to = new_claims["jti"]
    db.add(RefreshToken(jti=new_claims["jti"], user_id=user.id, ua_fp=new_claims["uaf"],
                        expires_at=_exp_naive(new_claims)))
    record(db, user.id, "user.refresh", f"user:{user.id}", "刷新令牌轮换")
    db.commit()
    return {**_token_payload(access, refresh), "user": user}


def logout(db: Session, user: User, claims: dict, refresh_token: str | None = None) -> None:
    db.add(RevokedToken(jti=claims["jti"], user_id=user.id, typ="access",
                        expires_at=_exp_naive(claims), reason="logout"))
    if refresh_token:
        try:
            rc = decode_token(refresh_token, "refresh")
            db.add(RevokedToken(jti=rc["jti"], user_id=user.id, typ="refresh",
                                expires_at=_exp_naive(rc), reason="logout"))
            rec = db.scalar(select(RefreshToken).where(RefreshToken.jti == rc["jti"]))
            if rec:
                rec.revoked = True
        except BizError:
            pass
    else:
        db.query(RefreshToken).filter(
            RefreshToken.user_id == user.id, RefreshToken.revoked.is_(False)
        ).update({"revoked": True})
    record(db, user.id, "user.logout", f"user:{user.id}", "退出登录")
    db.commit()


def change_password(db: Session, user: User, old_password: str, new_password: str) -> None:
    ok, _ = verify_password(old_password, user.password_hash)
    if not ok:
        raise BizError(ERR_UNAUTHORIZED, "原密码不正确", http_status=401)
    validate_password_strength(new_password)
    user.password_hash = hash_password(new_password)
    db.query(RefreshToken).filter(RefreshToken.user_id == user.id).update({"revoked": True})
    record(db, user.id, "user.change_password", f"user:{user.id}", "修改密码并吊销全部刷新令牌")
    db.commit()


def reset_password(db: Session, user: User, new_password: str) -> None:
    validate_password_strength(new_password)
    user.password_hash = hash_password(new_password)
    db.query(RefreshToken).filter(RefreshToken.user_id == user.id).update({"revoked": True})
    record(db, user.id, "user.reset_password", f"user:{user.id}", "验证码找回密码")
    db.commit()
