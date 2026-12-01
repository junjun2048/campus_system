"""登录与重置密码验证码。"""
import secrets
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.errors import BizError, ERR_PARAM, ERR_STATE, ERR_UNAUTHORIZED
from ..core.security import constant_equals, hmac_hex, utcnow_naive
from ..infra.audit import record
from ..infra.verification_delivery import deliver_code, mask_identifier, normalize_identifier
from ..models.user import User
from ..models.verification import VerificationCode

PURPOSE_RESET = "reset"


def user_by_email(db: Session, email: str) -> tuple[User | None, str]:
    try:
        channel, target = normalize_identifier(email)
    except BizError:
        raise BizError(ERR_PARAM, "请输入有效邮箱")
    if channel != "email":
        raise BizError(ERR_PARAM, "请使用有效邮箱")
    return db.scalar(select(User).where(User.email == target)), target


def _digest(target: str, purpose: str, code: str) -> str:
    return hmac_hex(f"{target}|{purpose}|{code}".encode(), "verification-code")


def request_code(db: Session, email: str) -> dict:
    purpose = PURPOSE_RESET
    user, target = user_by_email(db, email)
    public_result = {
        "channel": "email",
        "target": mask_identifier("email", target),
        "expires_in": settings.VERIFICATION_CODE_TTL_SECONDS,
    }
    now = utcnow_naive()
    latest = db.scalar(
        select(VerificationCode)
        .where(
            VerificationCode.target == target,
            VerificationCode.purpose == purpose,
        )
        .order_by(VerificationCode.created_at.desc())
    )
    if latest and (now - latest.created_at).total_seconds() < settings.VERIFICATION_CODE_COOLDOWN_SECONDS:
        raise BizError(ERR_STATE, "验证码发送过于频繁，请稍后再试", http_status=429)

    db.query(VerificationCode).filter(
        VerificationCode.target == target,
        VerificationCode.purpose == purpose,
        VerificationCode.consumed_at.is_(None),
    ).update({"consumed_at": now})

    code = f"{secrets.randbelow(1_000_000):06d}"
    db.add(VerificationCode(
        purpose=purpose,
        channel="email",
        target=target,
        code_hash=_digest(target, purpose, code),
        expires_at=now + timedelta(seconds=settings.VERIFICATION_CODE_TTL_SECONDS),
    ))
    if user is not None:
        record(db, user.id, "auth.code_request", f"user:{user.id}",
               f"purpose={purpose};channel=email")
    db.commit()
    if user is None or user.is_banned:
        return public_result
    return {**public_result, **deliver_code("email", target, code, purpose)}


def verify_code(db: Session, email: str, code: str) -> User:
    purpose = PURPOSE_RESET
    user, target = user_by_email(db, email)
    generic_error = BizError(ERR_UNAUTHORIZED, "验证码错误或已过期", http_status=401)
    if user is None:
        raise generic_error
    row = db.scalar(
        select(VerificationCode)
        .where(
            VerificationCode.target == target,
            VerificationCode.purpose == purpose,
            VerificationCode.consumed_at.is_(None),
        )
        .order_by(VerificationCode.created_at.desc())
    )
    now = utcnow_naive()
    if row is None or row.expires_at <= now or row.attempts >= settings.VERIFICATION_CODE_MAX_ATTEMPTS:
        raise generic_error
    if not constant_equals(row.code_hash, _digest(target, purpose, code)):
        row.attempts += 1
        db.commit()
        raise generic_error
    row.consumed_at = now
    record(db, user.id, "auth.code_verify", f"user:{user.id}", f"purpose={purpose}")
    db.commit()
    return user

