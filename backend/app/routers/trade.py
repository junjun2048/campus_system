from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user
from ..infra.response import ok
from ..schemas.trade import DealCreateIn, DealHandoffIn, DealReviewIn
from ..services import trade_service

router = APIRouter(prefix="/trade", tags=["分区一·闲置交易"])


@router.post("/posts/{post_id}/reserve")
def reserve(post_id: int, data: DealCreateIn, user=Depends(get_current_user),
            db: Session = Depends(get_db)):
    deal = trade_service.reserve(db, user, post_id, data.note)
    return ok(trade_service._deal_dict(db, deal), msg="预定成功，等待卖家同意")


@router.get("/posts/{post_id}/deals")
def deals_for_post(post_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(trade_service.deals_for_post(db, user, post_id))


@router.get("/deals/mine")
def my_deals(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(trade_service.my_deals(db, user))


@router.post("/deals/{deal_id}/agree")
def agree(deal_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    result = trade_service.agree(db, user, deal_id)
    return ok({
        "deal": trade_service._deal_dict(db, result["deal"]),
        "code": result["code"],          # 仅此一次返回的 8 位核验短码
        "ticket": result["ticket"],      # HMAC 交接凭证
        "hint": "请与买家线下交接时出示此 8 位短码，由卖家核验完成",
    }, msg="已同意，凭证已生成")


@router.post("/deals/{deal_id}/complete")
def complete(deal_id: int, data: DealHandoffIn, user=Depends(get_current_user),
             db: Session = Depends(get_db)):
    deal = trade_service.complete(db, user, deal_id, data.code)
    return ok(trade_service._deal_dict(db, deal), msg="核验通过，交接完成")


@router.post("/deals/{deal_id}/cancel")
def cancel(deal_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    deal = trade_service.cancel(db, user, deal_id)
    return ok(trade_service._deal_dict(db, deal), msg="已取消")


@router.post("/deals/{deal_id}/review")
def review(deal_id: int, data: DealReviewIn, user=Depends(get_current_user),
           db: Session = Depends(get_db)):
    """交易完成后互评（好评给被评人 +1 信用分）。"""
    return ok(trade_service.review_deal(db, user, deal_id, data.rating, data.comment),
              msg="评价已提交")


@router.get("/reviews/me")
def my_reviews(user=Depends(get_current_user), db: Session = Depends(get_db)):
    from ..services import trade_service as ts

    rows = ts.list_reviews(db, user.id)
    avg = round(sum(r["rating"] for r in rows) / len(rows), 2) if rows else None
    return ok({"items": rows, "count": len(rows), "average": avg})
