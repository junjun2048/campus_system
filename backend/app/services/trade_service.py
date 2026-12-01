"""闲置交易：预定 → 卖家同意 → 线下交接 → HMAC 核验短码完成。全程无任何支付。"""
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.errors import (
    BizError, ERR_DUPLICATE, ERR_FORBIDDEN, ERR_NOT_FOUND, ERR_STATE,
)
from ..core.security import handoff_ticket, new_handoff_code, utcnow_naive, verify_handoff_code
from ..infra.audit import record
from ..models.post import Post
from ..models.review import TradeReview
from ..models.trade import TradeDeal, TradeItem
from ..models.user import CreditLog, User

ACTIVE_STATUSES = ("reserved", "agreed")


def _notify(db: Session, user_id: int, title: str, body: str = "", link: str = "") -> None:
    from .notification_service import notify
    notify(db, user_id, "trade", title, body, link)


def _deal(db: Session, deal_id: int) -> TradeDeal:
    deal = db.get(TradeDeal, deal_id)
    if deal is None:
        raise BizError(ERR_NOT_FOUND, "交易记录不存在", http_status=404)
    return deal


def _item_of_post(db: Session, post_id: int) -> TradeItem:
    item = db.scalar(select(TradeItem).where(TradeItem.post_id == post_id))
    if item is None:
        raise BizError(ERR_NOT_FOUND, "该帖子不是有效的交易帖", http_status=404)
    return item


def reserve(db: Session, user: User, post_id: int, note: str = "") -> TradeDeal:
    post = db.get(Post, post_id)
    if post is None or post.section != "trade":
        raise BizError(ERR_NOT_FOUND, "交易帖不存在", http_status=404)
    if post.author_id == user.id:
        raise BizError(ERR_STATE, "不能预定自己发布的物品")

    item = _item_of_post(db, post_id)
    if item.status != "available":
        raise BizError(ERR_STATE, "该物品当前不可预定")

    exists = db.scalar(
        select(TradeDeal).where(
            TradeDeal.item_id == item.id,
            TradeDeal.buyer_id == user.id,
            TradeDeal.status.in_(ACTIVE_STATUSES),
        )
    )
    if exists:
        raise BizError(ERR_DUPLICATE, "你已提交过该物品的预定")

    deal = TradeDeal(item_id=item.id, post_id=post.id, buyer_id=user.id,
                     seller_id=post.author_id, status="reserved", note=note)
    item.status = "reserved"
    db.add(deal)
    db.flush()
    _notify(db, deal.seller_id, "有同学预定了你的物品",
            f"《{post.title}》收到预定申请" + (f"：{note}" if note else "") + "，请及时同意或取消。",
            f"/post/{post.id}")
    record(db, user.id, "trade.reserve", f"deal:{deal.id}", f"item={item.id}")
    db.commit()
    db.refresh(deal)
    return deal


def agree(db: Session, user: User, deal_id: int) -> dict:
    deal = _deal(db, deal_id)
    if deal.seller_id != user.id:
        raise BizError(ERR_FORBIDDEN, "只有卖家可以同意预定", http_status=403)
    if deal.status != "reserved":
        raise BizError(ERR_STATE, "当前状态不可同意")

    code, code_hmac = new_handoff_code()          # 短码仅此一次返回，库中只存 HMAC
    deal.status = "agreed"
    deal.agree_at = utcnow_naive()
    deal.handoff_code_hmac = code_hmac
    deal.handoff_ticket = handoff_ticket(deal.item_id, deal.buyer_id, deal.seller_id, code_hmac)
    record(db, user.id, "trade.agree", f"deal:{deal.id}", "生成 HMAC 交接凭证与核验短码")
    _notify(db, deal.buyer_id, "卖家已同意你的预定",
            f"《{post_title(db, deal)}》卖家已同意。请与卖家线下交接，交接时向卖家索取 8 位核验短码并填写确认。",
            f"/deals")
    db.commit()
    db.refresh(deal)
    return {"deal": deal, "code": code, "ticket": deal.handoff_ticket}


def complete(db: Session, user: User, deal_id: int, code: str) -> TradeDeal:
    deal = _deal(db, deal_id)
    if user.id not in (deal.buyer_id, deal.seller_id):
        raise BizError(ERR_FORBIDDEN, "无权操作该交易", http_status=403)
    if deal.status != "agreed":
        raise BizError(ERR_STATE, "仅已同意的交易可核验")
    if not deal.handoff_code_hmac or not verify_handoff_code(code, deal.handoff_code_hmac):
        raise BizError(ERR_STATE, "核验短码不正确")

    deal.status = "completed"
    deal.code_verified = True
    deal.complete_at = utcnow_naive()
    item = db.get(TradeItem, deal.item_id)
    if item:
        item.status = "dealt"
    record(db, user.id, "trade.complete", f"deal:{deal.id}", "核验通过，线下交接完成")
    other = deal.seller_id if user.id == deal.buyer_id else deal.buyer_id
    _notify(db, other, "交易已确认交接完成",
            f"《{post_title(db, deal)}》核验通过。你可以对本次交易进行评价。", "/deals")
    db.commit()
    db.refresh(deal)
    return deal


def cancel(db: Session, user: User, deal_id: int) -> TradeDeal:
    deal = _deal(db, deal_id)
    if user.id not in (deal.buyer_id, deal.seller_id):
        raise BizError(ERR_FORBIDDEN, "无权操作该交易", http_status=403)
    if deal.status in ("completed", "canceled"):
        raise BizError(ERR_STATE, "当前状态不可取消")
    deal.status = "canceled"
    item = db.get(TradeItem, deal.item_id)
    if item:
        item.status = "available"
    record(db, user.id, "trade.cancel", f"deal:{deal.id}", "")
    other = deal.seller_id if user.id == deal.buyer_id else deal.buyer_id
    _notify(db, other, "交易已被取消",
            f"{user.nickname or user.username} 取消了《{post_title(db, deal)}》的预定。", "/deals")
    db.commit()
    db.refresh(deal)
    return deal


def deals_for_post(db: Session, user: User, post_id: int) -> list[dict]:
    post = db.get(Post, post_id)
    if post is None:
        raise BizError(ERR_NOT_FOUND, "帖子不存在", http_status=404)
    if post.author_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只有发布者可以查看预定列表", http_status=403)
    rows = db.scalars(
        select(TradeDeal).where(TradeDeal.post_id == post_id).order_by(TradeDeal.created_at.desc())
    ).all()
    return [_deal_dict(db, d, user) for d in rows]


def my_deals(db: Session, user: User) -> list[dict]:
    rows = db.scalars(
        select(TradeDeal)
        .where((TradeDeal.buyer_id == user.id) | (TradeDeal.seller_id == user.id))
        .order_by(TradeDeal.created_at.desc())
    ).all()
    return [_deal_dict(db, d, user) for d in rows]


def post_title(db: Session, deal: TradeDeal) -> str:
    post = db.get(Post, deal.post_id)
    return post.title if post else f"交易#{deal.id}"


def _deal_dict(db: Session, deal: TradeDeal, viewer: User | None = None) -> dict:
    post = db.get(Post, deal.post_id)
    reviewed = False
    if viewer is not None:
        reviewed = db.scalar(
            select(TradeReview.id).where(
                TradeReview.deal_id == deal.id, TradeReview.from_user_id == viewer.id
            ).limit(1)
        ) is not None
    return {
        "id": deal.id,
        "item_id": deal.item_id,
        "post_id": deal.post_id,
        "buyer_id": deal.buyer_id,
        "seller_id": deal.seller_id,
        "status": deal.status,
        "agree_at": deal.agree_at.isoformat() if deal.agree_at else None,
        "complete_at": deal.complete_at.isoformat() if deal.complete_at else None,
        "code_verified": deal.code_verified,
        "note": deal.note,
        "post_title": post.title if post else "",
        "handoff_ticket": deal.handoff_ticket,
        "can_review": deal.status == "completed" and not reviewed,
        "my_reviewed": reviewed,
    }


def expire_stale_deals(db: Session) -> int:
    """超时自动释放：预定长期未被同意、同意后长期不交接 → 取消并归还物品。"""
    now = utcnow_naive()
    expired = 0

    reserve_deadline = now - timedelta(hours=settings.TRADE_RESERVE_TIMEOUT_HOURS)
    for deal in db.scalars(
        select(TradeDeal).where(TradeDeal.status == "reserved", TradeDeal.created_at <= reserve_deadline)
    ).all():
        deal.status = "canceled"
        item = db.get(TradeItem, deal.item_id)
        if item and item.status == "reserved":
            item.status = "available"
        for uid in (deal.buyer_id, deal.seller_id):
            _notify(db, uid, "预定已超时自动取消",
                    f"《{post_title(db, deal)}》超过 {settings.TRADE_RESERVE_TIMEOUT_HOURS} 小时未处理，系统已自动取消，物品重新开放预定。",
                    "/deals")
        expired += 1

    handoff_deadline = now - timedelta(days=settings.TRADE_HANDOFF_TIMEOUT_DAYS)
    for deal in db.scalars(
        select(TradeDeal).where(TradeDeal.status == "agreed", TradeDeal.agree_at <= handoff_deadline)
    ).all():
        deal.status = "canceled"
        item = db.get(TradeItem, deal.item_id)
        if item and item.status == "reserved":
            item.status = "available"
        for uid in (deal.buyer_id, deal.seller_id):
            _notify(db, uid, "交易超时自动关闭",
                    f"《{post_title(db, deal)}》超过 {settings.TRADE_HANDOFF_TIMEOUT_DAYS} 天未完成交接，系统已自动关闭，物品重新开放。",
                    "/deals")
        expired += 1

    if expired:
        db.commit()
    return expired


def review_deal(db: Session, user: User, deal_id: int, rating: int, comment: str = "") -> dict:
    """交易完成后双方互评；好评给被评人 +1 信用分（作为信用分的正向来源）。"""
    deal = _deal(db, deal_id)
    if deal.status != "completed":
        raise BizError(ERR_STATE, "交易完成后才能评价")
    if user.id not in (deal.buyer_id, deal.seller_id):
        raise BizError(ERR_FORBIDDEN, "无权评价该交易", http_status=403)
    if not 1 <= rating <= 5:
        raise BizError(ERR_STATE, "评分需在 1-5 星之间")
    exists = db.scalar(
        select(TradeReview.id).where(
            TradeReview.deal_id == deal.id, TradeReview.from_user_id == user.id
        ).limit(1)
    )
    if exists:
        raise BizError(ERR_DUPLICATE, "你已评价过该交易")

    to_id = deal.seller_id if user.id == deal.buyer_id else deal.buyer_id
    db.add(TradeReview(deal_id=deal.id, from_user_id=user.id, to_user_id=to_id,
                       rating=rating, comment=comment))
    if rating >= 4:
        target = db.get(User, to_id)
        if target:
            target.credit = min(200, target.credit + 1)
            db.add(CreditLog(user_id=to_id, delta=1, reason=f"交易获得 {rating} 星好评"))
    _notify(db, to_id, "你收到了一条交易评价",
            f"{user.nickname or user.username} 给了你 {rating} 星" + (f"：{comment}" if comment else ""),
            "/deals")
    record(db, user.id, "trade.review", f"deal:{deal.id}", f"rating={rating}")
    db.commit()
    return {"deal_id": deal.id, "rating": rating, "comment": comment}


def list_reviews(db: Session, user_id: int) -> list[dict]:
    rows = db.scalars(
        select(TradeReview).where(TradeReview.to_user_id == user_id)
        .order_by(TradeReview.created_at.desc()).limit(50)
    ).all()
    return [{
        "deal_id": r.deal_id, "from_user_id": r.from_user_id, "rating": r.rating,
        "comment": r.comment,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    } for r in rows]
