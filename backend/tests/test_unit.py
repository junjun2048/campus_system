"""不依赖 HTTP 与数据库的纯函数单元测试。"""
import base64

import pytest
from cryptography.exceptions import InvalidTag

from app.core.config import settings
from app.core.errors import BizError
from app.core.security import (
    aes_decrypt,
    aes_encrypt,
    chain_hash,
    constant_equals,
    derive_key,
    handoff_ticket,
    hash_password,
    new_handoff_code,
    validate_password_strength,
    verify_handoff_code,
    verify_password,
)
from app.core.validators import mask_contact, scan_content_risk, validate_username


pytestmark = pytest.mark.unit


def test_password_hash_uses_bcrypt_and_random_salt():
    first = hash_password("Campus@123")
    second = hash_password("Campus@123")

    assert first.startswith("$2b$")
    assert second.startswith("$2b$")
    assert first != second
    assert verify_password("Campus@123", first) is True


def test_password_verify_rejects_wrong_or_malformed_hash():
    stored = hash_password("Campus@123")

    assert verify_password("Wrong@123", stored) is False
    assert verify_password("Campus@123", "") is False
    assert verify_password("Campus@123", "not-a-password-hash") is False
    assert verify_password("Campus@123", "$pwd2$not-a-bcrypt-hash") is False


def test_password_strength_accepts_compliant_value():
    validate_password_strength("Campus@123")


def test_password_strength_rejects_too_short_value():
    with pytest.raises(BizError):
        validate_password_strength("Ab1@")


def test_password_strength_rejects_insufficient_character_classes():
    with pytest.raises(BizError):
        validate_password_strength("lowercase1")


def test_handoff_code_is_eight_digits_and_verifies_by_hmac():
    code, digest = new_handoff_code()

    assert len(code) == settings.HANDOFF_CODE_DIGITS
    assert code.isdigit()
    assert len(digest) == 64
    assert digest != code
    assert verify_handoff_code(code, digest) is True
    assert verify_handoff_code("0" * len(code), digest) is False


def test_handoff_ticket_binds_deal_context():
    digest = "a" * 64
    original = handoff_ticket(1, 2, 3, digest)

    assert original == handoff_ticket(1, 2, 3, digest)
    assert original != handoff_ticket(1, 9, 3, digest)
    assert len(original) == 64


def test_aes_gcm_round_trip_uses_random_nonce():
    first = aes_encrypt("线下自提联系方式", "message")
    second = aes_encrypt("线下自提联系方式", "message")

    assert first != second
    assert aes_decrypt(first, "message") == "线下自提联系方式"
    assert aes_decrypt(second, "message") == "线下自提联系方式"


def test_aes_gcm_rejects_wrong_purpose_or_tampered_ciphertext():
    token = aes_encrypt("仅双方可见", "match_contact")

    with pytest.raises(InvalidTag):
        aes_decrypt(token, "message")

    blob = bytearray(base64.b64decode(token))
    blob[-1] ^= 1
    tampered = base64.b64encode(blob).decode("ascii")
    with pytest.raises(InvalidTag):
        aes_decrypt(tampered, "match_contact")


def test_hkdf_and_hash_chain_are_deterministic_and_purpose_separated():
    message_key = derive_key("message")
    contact_key = derive_key("match_contact")
    first_hash = chain_hash("0" * 64, "trade.reserve:1")

    assert message_key != contact_key
    assert first_hash == chain_hash("0" * 64, "trade.reserve:1")
    assert first_hash != chain_hash("0" * 64, "trade.reserve:2")
    assert first_hash != chain_hash("1" * 64, "trade.reserve:1")
    assert constant_equals(first_hash, chain_hash("0" * 64, "trade.reserve:1"))
    assert not constant_equals(first_hash, "0" * 64)


def test_content_risk_username_and_masking_rules():
    risk = scan_content_risk("色情视频、赌博渠道，并以暴力方式威胁他人")

    assert risk["level"] == "high"
    assert set(risk["categories"]) == {"色情低俗", "暴力血腥", "违法违禁"}
    assert risk["has_prohibited"] is True
    assert scan_content_risk("正常校园活动")["level"] == "none"
    validate_username("student_2026")
    with pytest.raises(BizError):
        validate_username("a!")
    assert mask_contact("13800138000") == "13*******00"
