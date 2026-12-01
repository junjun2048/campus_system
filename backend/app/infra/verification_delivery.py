"""验证码发送适配器。生产环境必须配置 SMTP 或短信网关。"""
import logging
import re
import smtplib
from email.message import EmailMessage

from ..core.config import settings
from ..core.errors import BizError, ERR_PARAM, ERR_STATE

logger = logging.getLogger(__name__)
EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")
PHONE_RE = re.compile(r"^\+?[0-9][0-9 -]{5,19}$")
RESERVED_DOMAINS = {
    "example.com", "example.net", "example.org", "localhost",
}
RESERVED_SUFFIXES = (".test", ".example", ".invalid", ".localhost", ".local")


def normalize_identifier(identifier: str) -> tuple[str, str]:
    value = (identifier or "").strip()
    if EMAIL_RE.fullmatch(value):
        return "email", value.lower()
    normalized_phone = re.sub(r"[\s-]", "", value)
    if PHONE_RE.fullmatch(value):
        return "phone", normalized_phone
    raise BizError(ERR_PARAM, "请输入有效的邮箱或手机号")


def mask_identifier(channel: str, target: str) -> str:
    if channel == "email":
        local, _, domain = target.partition("@")
        return f"{local[:2]}***@{domain}"
    return f"{target[:3]}****{target[-4:]}"


def is_non_deliverable_email(email: str) -> bool:
    domain = email.rpartition("@")[2].strip().lower().rstrip(".")
    return domain in RESERVED_DOMAINS or any(
        domain.endswith(suffix) for suffix in RESERVED_SUFFIXES
    )


def _send_email(target: str, code: str, purpose: str) -> None:
    if is_non_deliverable_email(target):
        raise RuntimeError("保留测试域名不发送真实邮件")
    if not settings.SMTP_HOST or not settings.SMTP_FROM:
        raise RuntimeError("SMTP 未配置")
    message = EmailMessage()
    action = "登录" if purpose == "login" else "重置密码"
    message["Subject"] = f"校园墙{action}验证码"
    message["From"] = settings.SMTP_FROM
    message["To"] = target
    message.set_content(f"你的校园墙{action}验证码是 {code}，5 分钟内有效。请勿转发给他人。")
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as smtp:
        if settings.SMTP_USE_TLS:
            smtp.starttls()
        if settings.SMTP_USERNAME:
            smtp.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        smtp.send_message(message)


def deliver_code(channel: str, target: str, code: str, purpose: str) -> dict:
    if channel != "email":
        raise BizError(ERR_PARAM, "验证码仅支持通过邮箱发送")
    try:
        _send_email(target, code, purpose)
    except RuntimeError:
        if settings.DEBUG and settings.APP_ENV.lower() == "dev":
            logger.warning("开发环境验证码 %s=%s，用途=%s", target, code, purpose)
            return {"delivery": "debug", "debug_code": code}
        raise BizError(ERR_STATE, "验证码发送服务暂不可用", http_status=503)
    except smtplib.SMTPException as exc:
        logger.error("验证码发送失败 channel=%s error=%s", channel, type(exc).__name__)
        raise BizError(ERR_STATE, "验证码发送失败，请稍后重试", http_status=503)
    return {"delivery": channel}

