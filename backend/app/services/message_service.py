"""站内消息：正文使用 AES-256-GCM 加密落库，读取时解密。"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..core.errors import BizError, ERR_NOT_FOUND, ERR_PARAM
from ..core.security import aes_decrypt, aes_encrypt, utcnow_naive
from ..infra.audit import record
from ..models.message import Message
from ..models.user import User

PURPOSE = "message"


def _conv_key(a: int, b: int) -> str:
    lo, hi = (a, b) if a < b else (b, a)
    return f"{lo}-{hi}"


def send_message(db: Session, sender: User, receiver_id: int, body: str) -> dict:
    if receiver_id == sender.id:
        raise BizError(ERR_PARAM, "不能给自己发送消息")
    receiver = db.get(User, receiver_id)
    if receiver is None:
        raise BizError(ERR_NOT_FOUND, "接收者不存在", http_status=404)
    msg = Message(
        sender_id=sender.id,
        receiver_id=receiver_id,
        conv_key=_conv_key(sender.id, receiver_id),
        body_enc=aes_encrypt(body, PURPOSE),          # 密文入库
    )
    db.add(msg)
    db.flush()
    record(db, sender.id, "message.send", f"message:{msg.id}", f"to={receiver_id}")
    db.commit()
    db.refresh(msg)
    return _msg_dict(msg)


def _msg_dict(msg: Message) -> dict:
    return {
        "id": msg.id,
        "sender_id": msg.sender_id,
        "receiver_id": msg.receiver_id,
        "body": aes_decrypt(msg.body_enc, PURPOSE),   # 读取时解密
        "read_at": msg.read_at.isoformat() if msg.read_at else None,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
    }


def conversations(db: Session, user: User) -> list[dict]:
    rows = db.scalars(
        select(Message)
        .where((Message.sender_id == user.id) | (Message.receiver_id == user.id))
        .order_by(Message.created_at.desc())
    ).all()
    seen: dict[str, dict] = {}
    for msg in rows:
        if msg.conv_key in seen:
            if msg.read_at is None and msg.receiver_id == user.id:
                seen[msg.conv_key]["unread"] += 1
            continue
        partner_id = msg.receiver_id if msg.sender_id == user.id else msg.sender_id
        partner = db.get(User, partner_id)
        seen[msg.conv_key] = {
            "conv_key": msg.conv_key,
            "partner": {"id": partner_id, "nickname": (partner.nickname or partner.username) if partner else "",
                        "avatar": partner.avatar if partner else None},
            "last_message": aes_decrypt(msg.body_enc, PURPOSE),
            "last_at": msg.created_at.isoformat() if msg.created_at else None,
            "unread": 1 if (msg.read_at is None and msg.receiver_id == user.id) else 0,
        }
    return list(seen.values())


def thread(db: Session, user: User, partner_id: int, page: int = 1, page_size: int = 50) -> list[dict]:
    key = _conv_key(user.id, partner_id)
    rows = db.scalars(
        select(Message).where(Message.conv_key == key).order_by(Message.created_at.asc())
    ).all()
    return [_msg_dict(m) for m in rows[-(page_size * page):]]


def mark_read(db: Session, user: User, partner_id: int) -> int:
    key = _conv_key(user.id, partner_id)
    rows = db.scalars(
        select(Message).where(
            Message.conv_key == key, Message.receiver_id == user.id, Message.read_at.is_(None)
        )
    ).all()
    for m in rows:
        m.read_at = utcnow_naive()
    db.commit()
    return len(rows)


def unread_total(db: Session, user: User) -> int:
    """我收到的未读消息总数（用于导航红点）。"""
    return db.scalar(
        select(func.count()).select_from(Message)
        .where(Message.receiver_id == user.id, Message.read_at.is_(None))
    ) or 0
