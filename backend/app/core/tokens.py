"""JWT 双令牌：标准声明 iss/aud/jti/typ + 访问/刷新分离 + UA 指纹绑定。"""
import hashlib
import secrets
from datetime import timedelta

import jwt

from .config import settings
from .errors import BizError, ERR_UNAUTHORIZED, ERR_TOKEN_EXPIRED
from .security import derive_key, utcnow

ALGORITHM = "HS256"
ACCESS_SECRET = derive_key("jwt/access")     # 访问令牌与刷新令牌使用不同子密钥
REFRESH_SECRET = derive_key("jwt/refresh")


def ua_fingerprint(user_agent: str) -> str:
    return hashlib.sha256((user_agent or "").encode("utf-8")).hexdigest()[:32]


def _claims(user_id: int, typ: str, ttl: timedelta, ua_fp: str) -> dict:
    now = utcnow()
    return {
        "iss": settings.JWT_ISS,
        "aud": settings.JWT_AUD,
        "sub": str(user_id),
        "typ": typ,                          # access / refresh
        "jti": secrets.token_urlsafe(24),    # CSPRNG 唯一 id，用于吊销与轮换
        "iat": int(now.timestamp()),
        "exp": int((now + ttl).timestamp()),
        "uaf": ua_fp,                        # User-Agent 指纹
    }


def create_access_token(user_id: int, user_agent: str) -> str:
    c = _claims(user_id, "access",
                timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MIN),
                ua_fingerprint(user_agent))
    return jwt.encode(c, ACCESS_SECRET, algorithm=ALGORITHM)


def create_refresh_token(user_id: int, user_agent: str) -> tuple[str, dict]:
    c = _claims(user_id, "refresh",
                timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
                ua_fingerprint(user_agent))
    return jwt.encode(c, REFRESH_SECRET, algorithm=ALGORITHM), c


def decode_token(token: str, expected_typ: str) -> dict:
    secret = ACCESS_SECRET if expected_typ == "access" else REFRESH_SECRET
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=[ALGORITHM],
            audience=settings.JWT_AUD,
            issuer=settings.JWT_ISS,
            options={"require": ["exp", "iat", "iss", "aud", "sub", "jti", "typ"]},
        )
    except jwt.ExpiredSignatureError:
        raise BizError(ERR_TOKEN_EXPIRED, "令牌已过期", http_status=401)
    except jwt.PyJWTError as exc:
        raise BizError(ERR_UNAUTHORIZED, f"令牌无效：{exc}", http_status=401)
    if payload.get("typ") != expected_typ:
        raise BizError(ERR_UNAUTHORIZED, "令牌类型不匹配", http_status=401)
    return payload
