"""密码技术落地：密码哈希、AES-256-GCM、HMAC、HKDF、哈希链、恒定时比较、CSPRNG。"""
import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timezone

import bcrypt
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from .config import settings
from .errors import BizError, ERR_PWD_WEAK


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def utcnow_naive() -> datetime:
    """数据库列（DateTime，无时区）统一使用朴素 UTC 时间。"""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def to_naive(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


# --------------------------------------------------------------------------
# 一、密码：bcrypt + 服务端 pepper + 方案版本号，登录时无感升级
# --------------------------------------------------------------------------

def _pepper(password: str) -> bytes:
    """先 HMAC-SHA256(password, pepper) 再交给 bcrypt：规避 bcrypt 的 72 字节截断。"""
    return hmac.new(settings.PASSWORD_PEPPER.encode(), password.encode("utf-8"), hashlib.sha256).digest()


def hash_password(password: str) -> str:
    digest = bcrypt.hashpw(_pepper(password), bcrypt.gensalt(rounds=settings.BCRYPT_ROUNDS))
    return f"$pwd{settings.CURRENT_PWD_SCHEME}${digest.decode()}"


def verify_password(password: str, stored: str) -> tuple[bool, bool]:
    """返回 (是否通过, 是否需要无感升级)。"""
    if not stored or not stored.startswith("$pwd"):
        return False, False
    try:
        scheme = int(stored.split("$")[1].replace("pwd", ""))
        raw = stored.split("$", 2)[2]
    except (IndexError, ValueError):
        return False, False

    if scheme >= 2:
        ok = bcrypt.checkpw(_pepper(password), raw.encode())
        return ok, False

    # 方案 1（历史）：无 pepper 的 bcrypt；校验通过后升级到当前方案
    ok = bcrypt.checkpw(password.encode("utf-8"), raw.encode())
    return ok, ok


def validate_password_strength(pwd: str) -> None:
    if not (settings.PWD_MIN_LEN <= len(pwd) <= settings.PWD_MAX_LEN):
        raise BizError(ERR_PWD_WEAK, f"密码长度需在 {settings.PWD_MIN_LEN}-{settings.PWD_MAX_LEN} 位")
    kinds = sum([
        any(c.islower() for c in pwd),
        any(c.isupper() for c in pwd),
        any(c.isdigit() for c in pwd),
        any(not c.isalnum() for c in pwd),
    ])
    if kinds < 3:
        raise BizError(ERR_PWD_WEAK, "密码需包含大写/小写/数字/符号中的至少三类")


# --------------------------------------------------------------------------
# 二、HKDF-SHA256 密钥派生（不同用途派生独立子密钥）
# --------------------------------------------------------------------------

def derive_key(purpose: str, length: int = 32) -> bytes:
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=length,
        salt=b"campus-wall-hkdf-salt",
        info=f"campus-wall/{purpose}".encode(),
    )
    return hkdf.derive(settings.MASTER_KEY.encode())


# --------------------------------------------------------------------------
# 三、AES-256-GCM 对称加密（站内消息正文、恋爱问卷联系方式）
# --------------------------------------------------------------------------

def aes_encrypt(plaintext: str, purpose: str) -> str:
    key = derive_key(purpose)
    nonce = secrets.token_bytes(12)                                   # CSPRNG
    ct = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), purpose.encode())  # 用途作为 AAD
    return base64.b64encode(nonce + ct).decode()


def aes_decrypt(token: str, purpose: str) -> str:
    key = derive_key(purpose)
    blob = base64.b64decode(token)
    nonce, ct = blob[:12], blob[12:]
    return AESGCM(key).decrypt(nonce, ct, purpose.encode()).decode("utf-8")


# --------------------------------------------------------------------------
# 四、HMAC-SHA256：交易交接凭证 + 核验短码
# --------------------------------------------------------------------------

def hmac_hex(message: bytes, purpose: str) -> str:
    return hmac.new(derive_key(f"hmac/{purpose}"), message, hashlib.sha256).hexdigest()


def new_handoff_code() -> tuple[str, str]:
    """生成核验短码与其 HMAC。短码仅返回一次，数据库只存 HMAC。"""
    n = secrets.randbelow(10 ** settings.HANDOFF_CODE_DIGITS)          # CSPRNG
    code = str(n).zfill(settings.HANDOFF_CODE_DIGITS)
    return code, hmac_hex(code.encode(), "handoff")


def verify_handoff_code(code: str, code_hmac: str) -> bool:
    return hmac.compare_digest(hmac_hex(code.encode(), "handoff"), code_hmac)   # 恒定时比较


def handoff_ticket(item_id: int, buyer_id: int, seller_id: int, code_hmac: str) -> str:
    payload = f"{item_id}|{buyer_id}|{seller_id}|{code_hmac}"
    return hmac_hex(payload.encode(), "handoff-ticket")


# --------------------------------------------------------------------------
# 五、SHA-256 哈希链：防篡改操作日志
# --------------------------------------------------------------------------

GENESIS_HASH = "0" * 64


def chain_hash(prev_hash: str, payload: str) -> str:
    h = hashlib.sha256()
    h.update((prev_hash or GENESIS_HASH).encode())
    h.update(b"|")
    h.update(payload.encode())
    return h.hexdigest()


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def constant_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a or "", b or "")
