"""跨帖撮合：让「信息撮合平台」名副其实。

- 闲置交易：求购 ↔ 出售 / 交换
- 失物招领：寻物启事 ↔ 拾物招领
- 拼 车：余座招拼 ↔ 求拼同行（同起讫点加分）

采用关键词/bigram 相似度 + 地点与时间加成，纯本地计算，无需模型与外部服务。
"""
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.activity import Activity
from ..models.carpool import Carpool
from ..models.lost import LostItem
from ..models.post import STATUS_PUBLISHED, Post
from ..models.trade import TradeItem

# 交易分区中互为对手的类型
TRADE_COUNTERPART = {
    "buy": ("sell", "exchange"),
    "sell": ("buy",),
    "exchange": ("buy", "exchange"),
    "borrow": ("borrow", "sell"),
}


def keywords(text: str) -> set[str]:
    """中文按 2-gram 切分、英文数字按词切分，用于粗略相似度。"""
    text = text or ""
    kws = {w for w in re.findall(r"[A-Za-z0-9]{2,}", text.lower())}
    for run in re.findall(r"[\u4e00-\u9fff]+", text):
        if len(run) == 1:
            kws.add(run)
        for i in range(len(run) - 1):
            kws.add(run[i:i + 2])
    return kws


def _similarity(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    return inter / max(1, min(len(a), len(b)))


def _base(*counterparts: str, section: str):
    return select(Post).where(
        Post.section == section,
        Post.status == STATUS_PUBLISHED,
        *counterparts,
    )


def _related_trade(db: Session, post: Post, limit: int) -> list[dict]:
    item = db.scalar(select(TradeItem).where(TradeItem.post_id == post.id))
    if item is None:
        return []
    targets = TRADE_COUNTERPART.get(item.trade_type, ())
    if not targets:
        return []
    mine = keywords(f"{post.title} {post.body} {' '.join(post.tags or [])}")
    rows = db.execute(
        select(Post, TradeItem).join(TradeItem, TradeItem.post_id == Post.id).where(
            Post.section == "trade", Post.status == STATUS_PUBLISHED,
            Post.id != post.id, TradeItem.trade_type.in_(targets),
        )
    ).all()
    out = []
    for other, other_item in rows:
        sim = _similarity(mine, keywords(f"{other.title} {other.body} {' '.join(other.tags or [])}"))
        score = sim
        reasons = [f"关键词匹配度 {int(sim * 100)}%"]
        if item.location and other_item.location and item.location == other_item.location:
            score += 0.2
            reasons.append(f"同一地点：{item.location}")
        if score <= 0.15:
            continue
        out.append({
            "post_id": other.id, "title": other.title, "section": other.section,
            "score": round(min(1.0, score), 3), "reason": "；".join(reasons),
            "detail": {"trade_type": other_item.trade_type, "price": other_item.price,
                       "location": other_item.location},
        })
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[:limit]


def _related_lost(db: Session, post: Post, limit: int) -> list[dict]:
    item = db.scalar(select(LostItem).where(LostItem.post_id == post.id))
    if item is None:
        return []
    target = "found" if item.lost_type == "lost" else "lost"
    mine = keywords(f"{post.title} {item.item_name} {item.place}")
    rows = db.execute(
        select(Post, LostItem).join(LostItem, LostItem.post_id == Post.id).where(
            Post.section == "lost", Post.status == STATUS_PUBLISHED,
            Post.id != post.id, LostItem.lost_type == target,
        )
    ).all()
    out = []
    for other, other_item in rows:
        sim = _similarity(mine, keywords(f"{other.title} {other_item.item_name} {other_item.place}"))
        score = sim
        reasons = [f"物品/描述相似度 {int(sim * 100)}%"]
        if item.place and other_item.place and item.place == other_item.place:
            score += 0.25
            reasons.append(f"同一地点：{item.place}")
        if score <= 0.15:
            continue
        out.append({
            "post_id": other.id, "title": other.title, "section": other.section,
            "score": round(min(1.0, score), 3), "reason": "；".join(reasons),
            "detail": {"lost_type": other_item.lost_type, "item_name": other_item.item_name,
                       "place": other_item.place},
        })
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[:limit]


def _related_carpool(db: Session, post: Post, limit: int) -> list[dict]:
    mine = db.scalar(select(Carpool).where(Carpool.post_id == post.id))
    if mine is None:
        return []
    target = "seek" if mine.direction == "offer" else "offer"
    mine_kw = keywords(f"{post.title} {post.body} {mine.origin} {mine.destination}")
    rows = db.execute(
        select(Post, Carpool).join(Carpool, Carpool.post_id == Post.id).where(
            Post.section == "carpool", Post.status == STATUS_PUBLISHED,
            Post.id != post.id, Carpool.direction == target,
        )
    ).all()
    out = []
    for other, other_c in rows:
        sim = _similarity(mine_kw, keywords(
            f"{other.title} {other.body} {other_c.origin} {other_c.destination}"))
        score = sim
        reasons = [f"路线相似度 {int(sim * 100)}%"]
        same_route = (mine.origin and mine.origin == other_c.origin) or \
                     (mine.destination and mine.destination == other_c.destination)
        if same_route:
            score += 0.25
            reasons.append(f"路线重合：{other_c.origin} → {other_c.destination}")
        if mine.depart_at and other_c.depart_at:
            gap = abs((mine.depart_at - other_c.depart_at).total_seconds()) / 3600.0
            if gap <= 6:
                score += 0.15
                reasons.append("出发时间接近")
        if score <= 0.15:
            continue
        out.append({
            "post_id": other.id, "title": other.title, "section": other.section,
            "score": round(min(1.0, score), 3), "reason": "；".join(reasons),
            "detail": {"direction": other_c.direction, "origin": other_c.origin,
                       "destination": other_c.destination,
                       "depart_at": other_c.depart_at.isoformat() if other_c.depart_at else None,
                       "seats_left": max(0, other_c.seats_total - other_c.seats_taken)},
        })
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[:limit]


HANDLERS = {"trade": _related_trade, "lost": _related_lost, "carpool": _related_carpool}


def related_posts(db: Session, post: Post, limit: int = 5) -> list[dict]:
    handler = HANDLERS.get(post.section)
    if handler is None:
        return []
    return handler(db, post, limit)


def related_for_author(db: Session, post: Post, author_id: int, limit: int = 5) -> list[dict]:
    """发布成功后给作者的撮合提示（排除自己的帖子）。"""
    return [r for r in related_posts(db, post, limit * 2) if r["post_id"] != post.id][:limit]
