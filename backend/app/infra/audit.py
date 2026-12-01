"""防篡改操作日志：SHA-256 哈希链，后台可一键校验。"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.security import chain_hash, GENESIS_HASH, utcnow


def _payload(actor_id, action, target, detail, ts) -> str:
    return f"{actor_id}|{action}|{target}|{detail}|{ts}"


def record(db: Session, actor_id: int | None, action: str, target: str = "", detail: str = ""):
    from ..models.audit import OperationLog

    prev = db.scalar(select(OperationLog).order_by(OperationLog.id.desc()).limit(1))
    prev_hash = prev.curr_hash if prev else GENESIS_HASH
    ts = utcnow().timestamp()
    log = OperationLog(
        actor_id=actor_id,
        action=action,
        target=target,
        detail=detail,
        ts=ts,
        prev_hash=prev_hash,
        curr_hash=chain_hash(prev_hash, _payload(actor_id, action, target, detail, ts)),
    )
    db.add(log)
    db.flush()
    return log


def verify_chain(db: Session) -> dict:
    from ..models.audit import OperationLog

    logs = db.scalars(select(OperationLog).order_by(OperationLog.id.asc())).all()
    prev_hash = GENESIS_HASH
    for index, log in enumerate(logs):
        expected = chain_hash(prev_hash, _payload(log.actor_id, log.action, log.target, log.detail, log.ts))
        if log.prev_hash != prev_hash or log.curr_hash != expected:
            return {
                "ok": False,
                "total": len(logs),
                "checked": index,
                "broken_at": log.id,
                "reason": "哈希链断裂，日志可能被篡改或删除",
            }
        prev_hash = log.curr_hash
    return {"ok": True, "total": len(logs), "checked": len(logs), "broken_at": None, "tail_hash": prev_hash}
