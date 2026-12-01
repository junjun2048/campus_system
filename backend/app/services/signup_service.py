"""拼车报名与校园活动报名（申请 → 发布者审核）。"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.errors import BizError, ERR_DUPLICATE, ERR_FORBIDDEN, ERR_NOT_FOUND, ERR_STATE
from ..core.security import aes_decrypt, aes_encrypt, utcnow_naive
from ..infra.audit import record
from ..models.activity import Activity, ActivitySignup
from ..models.carpool import Carpool, CarpoolSignup
from ..models.post import STATUS_CLOSED, Post
from ..models.user import User


def _notify(db: Session, user_id: int, ntype: str, title: str, body: str = "", link: str = "") -> None:
    from .notification_service import notify
    notify(db, user_id, ntype, title, body, link)


def carpool_invite(db: Session, user: User, post_id: int, target_post_id: int) -> dict:
    """招拼发布者向方向互补的求拼帖作者发送匹配邀请。"""
    mine = db.get(Post, post_id)
    target = db.get(Post, target_post_id)
    if mine is None or mine.section != "carpool":
        raise BizError(ERR_NOT_FOUND, "我的拼车帖不存在", http_status=404)
    if mine.author_id != user.id:
        raise BizError(ERR_FORBIDDEN, "只能从自己发布的拼车帖发起邀请", http_status=403)
    if target is None or target.section != "carpool" or target.status != "published":
        raise BizError(ERR_NOT_FOUND, "目标拼车帖不存在或未公开", http_status=404)
    if target.author_id == user.id:
        raise BizError(ERR_STATE, "不能邀请自己")

    mine_detail = db.scalar(select(Carpool).where(Carpool.post_id == post_id))
    target_detail = db.scalar(select(Carpool).where(Carpool.post_id == target_post_id))
    if mine_detail is None or target_detail is None:
        raise BizError(ERR_NOT_FOUND, "拼车扩展信息不存在", http_status=404)
    expected = "seek" if mine_detail.direction == "offer" else "offer"
    if target_detail.direction != expected:
        raise BizError(ERR_STATE, "只能邀请方向互补的拼车帖")

    _notify(
        db,
        target.author_id,
        "carpool",
        "收到拼车匹配邀请",
        f"{mine.title} 邀请你匹配 {target.title}",
        f"/post/{post_id}",
    )
    record(db, user.id, "carpool.invite", f"post:{post_id}->post:{target_post_id}",
           f"score_pair={mine_detail.direction}/{target_detail.direction}")
    db.commit()
    return {
        "post_id": target_post_id,
        "source_post_id": post_id,
        "status": "invited",
    }


# ------------------------------- 拼车 -------------------------------

def carpool_signup(db: Session, user: User, post_id: int, seats: int = 1, note: str = "",
                   contact: str = "") -> CarpoolSignup:
    post = db.get(Post, post_id)
    if post is None or post.section != "carpool":
        raise BizError(ERR_NOT_FOUND, "拼车帖不存在", http_status=404)
    if post.author_id == user.id:
        raise BizError(ERR_STATE, "不能报名自己发布的拼车")
    if post.expires_at and post.expires_at <= utcnow_naive():
        raise BizError(ERR_STATE, "已过报名截止时间")

    existing = db.scalar(
        select(CarpoolSignup).where(
            CarpoolSignup.carpool_post_id == post_id, CarpoolSignup.user_id == user.id
        )
    )
    if existing and existing.status != "canceled":
        raise BizError(ERR_DUPLICATE, "你已报名该拼车")

    if existing:
        existing.status, existing.seats, existing.note = "pending", seats, note
        if contact.strip():
            existing.contact_enc = aes_encrypt(contact.strip(), "carpool-signup-contact")
        signup = existing
    else:
        signup = CarpoolSignup(
            carpool_post_id=post_id,
            user_id=user.id,
            seats=seats,
            note=note,
            contact_enc=aes_encrypt(contact.strip(), "carpool-signup-contact") if contact.strip() else "",
        )
        db.add(signup)
    db.flush()
    _notify(db, post.author_id, "signup", "有同学申请拼车",
            f"{user.nickname or user.username} 申请 {seats} 个座位" + (f"：{note}" if note else ""),
            f"/post/{post_id}")
    record(db, user.id, "carpool.signup", f"signup:{signup.id}", f"post={post_id}")
    db.commit()
    db.refresh(signup)
    return signup


def carpool_review(db: Session, user: User, signup_id: int, action: str) -> CarpoolSignup:
    signup = db.get(CarpoolSignup, signup_id)
    if signup is None:
        raise BizError(ERR_NOT_FOUND, "报名记录不存在", http_status=404)
    post = db.get(Post, signup.carpool_post_id)
    if post is None or post.author_id != user.id:
        raise BizError(ERR_FORBIDDEN, "只有发布者可以审核报名", http_status=403)

    carpool = db.scalar(select(Carpool).where(Carpool.post_id == signup.carpool_post_id))
    if action == "approve":
        if signup.status == "approved":
            raise BizError(ERR_STATE, "该报名已通过")
        if carpool and carpool.seats_taken + signup.seats > carpool.seats_total:
            raise BizError(ERR_STATE, "余座不足")
        if carpool:
            carpool.seats_taken += signup.seats
        signup.status = "approved"
        _notify(db, signup.user_id, "signup", "拼车报名已通过",
                f"《{post.title}》拼车报名已通过，匹配双方的联系方式已解锁。",
                f"/post/{post.id}")
        applicant = db.get(User, signup.user_id)
        _notify(db, post.author_id, "signup", "拼车匹配已确认",
                f"《{post.title}》已与"
                f"{(applicant.nickname or applicant.username) if applicant else '同行同学'}"
                "确认拼车，双方联系方式已解锁。",
                f"/post/{post.id}")
        if carpool and carpool.seats_taken >= carpool.seats_total:
            post.status = STATUS_CLOSED          # 满员自动结束
    elif action == "reject":
        signup.status = "rejected"
        _notify(db, signup.user_id, "signup", "拼车报名未通过",
                f"《{post.title}》的拼车报名未通过。", f"/post/{post.id}")
    else:
        raise BizError(ERR_STATE, "审核动作需为 approve / reject")
    record(db, user.id, f"carpool.{action}", f"signup:{signup.id}", "")
    db.commit()
    db.refresh(signup)
    return signup


def carpool_contacts(db: Session, user: User, signup_id: int) -> dict:
    signup = db.get(CarpoolSignup, signup_id)
    if signup is None:
        raise BizError(ERR_NOT_FOUND, "报名记录不存在", http_status=404)
    post = db.get(Post, signup.carpool_post_id)
    if post is None:
        raise BizError(ERR_NOT_FOUND, "拼车帖不存在", http_status=404)
    if user.id not in (signup.user_id, post.author_id):
        raise BizError(ERR_FORBIDDEN, "无权查看该拼车联系方式", http_status=403)
    if signup.status != "approved":
        raise BizError(ERR_STATE, "只有确认后的拼车才能查看联系方式")

    carpool = db.scalar(select(Carpool).where(Carpool.post_id == post.id))
    publisher_contact = ""
    applicant_contact = ""
    if carpool and carpool.contact_enc:
        publisher_contact = aes_decrypt(carpool.contact_enc, "carpool-post-contact")
    if signup.contact_enc:
        applicant_contact = aes_decrypt(signup.contact_enc, "carpool-signup-contact")
    return {
        "signup_id": signup.id,
        "post_id": post.id,
        "publisher_contact": publisher_contact,
        "applicant_contact": applicant_contact,
    }


def carpool_signups(db: Session, user: User, post_id: int) -> list[CarpoolSignup]:
    post = db.get(Post, post_id)
    if post is None:
        raise BizError(ERR_NOT_FOUND, "帖子不存在", http_status=404)
    if post.author_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只有发布者可以查看报名", http_status=403)
    return db.scalars(
        select(CarpoolSignup).where(CarpoolSignup.carpool_post_id == post_id)
        .order_by(CarpoolSignup.created_at.desc())
    ).all()


def carpool_cancel(db: Session, user: User, signup_id: int) -> CarpoolSignup:
    """申请人取消拼车报名；已通过的报名会释放占用的座位。"""
    signup = db.get(CarpoolSignup, signup_id)
    if signup is None:
        raise BizError(ERR_NOT_FOUND, "报名记录不存在", http_status=404)
    post = db.get(Post, signup.carpool_post_id)
    if signup.user_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只能取消自己的报名", http_status=403)
    if signup.status == "canceled":
        raise BizError(ERR_STATE, "该报名已取消")

    if signup.status == "approved":
        carpool = db.scalar(select(Carpool).where(Carpool.post_id == signup.carpool_post_id))
        if carpool and carpool.seats_taken >= signup.seats:
            carpool.seats_taken -= signup.seats
        if post and post.status == STATUS_CLOSED:      # 有座位空出则重新开放
            post.status = "published"
    signup.status = "canceled"
    if post:
        _notify(db, post.author_id, "signup", "有同学取消拼车报名",
                f"{user.nickname or user.username} 取消了《{post.title}》的报名。", f"/post/{post.id}")
    record(db, user.id, "carpool.cancel", f"signup:{signup.id}", "")
    db.commit()
    db.refresh(signup)
    return signup


# ------------------------------- 活动 -------------------------------

def activity_signup(db: Session, user: User, post_id: int, note: str = "") -> ActivitySignup:
    post = db.get(Post, post_id)
    if post is None or post.section != "activity":
        raise BizError(ERR_NOT_FOUND, "活动帖不存在", http_status=404)
    if post.author_id == user.id:
        raise BizError(ERR_STATE, "不能报名自己发布的活动")

    activity = db.scalar(select(Activity).where(Activity.post_id == post_id))
    if activity and activity.signup_deadline and activity.signup_deadline <= utcnow_naive():
        raise BizError(ERR_STATE, "已过报名截止时间")

    existing = db.scalar(
        select(ActivitySignup).where(
            ActivitySignup.activity_post_id == post_id, ActivitySignup.user_id == user.id
        )
    )
    if existing and existing.status != "canceled":
        raise BizError(ERR_DUPLICATE, "你已报名该活动")

    if existing:
        existing.status, existing.note = "pending", note
        signup = existing
    else:
        signup = ActivitySignup(activity_post_id=post_id, user_id=user.id, note=note)
        db.add(signup)
    db.flush()
    _notify(db, post.author_id, "signup", "有同学报名活动",
            f"{user.nickname or user.username} 报名了《{post.title}》" + (f"：{note}" if note else ""),
            f"/post/{post_id}")
    record(db, user.id, "activity.signup", f"signup:{signup.id}", f"post={post_id}")
    db.commit()
    db.refresh(signup)
    return signup


def activity_review(db: Session, user: User, signup_id: int, action: str) -> ActivitySignup:
    signup = db.get(ActivitySignup, signup_id)
    if signup is None:
        raise BizError(ERR_NOT_FOUND, "报名记录不存在", http_status=404)
    post = db.get(Post, signup.activity_post_id)
    if post is None or post.author_id != user.id:
        raise BizError(ERR_FORBIDDEN, "只有发布者可以审核报名", http_status=403)

    activity = db.scalar(select(Activity).where(Activity.post_id == signup.activity_post_id))
    if action == "approve":
        if signup.status == "approved":
            raise BizError(ERR_STATE, "该报名已通过")
        if activity and activity.quota and activity.signup_count + 1 > activity.quota:
            raise BizError(ERR_STATE, "名额已满")
        if activity:
            activity.signup_count += 1
        signup.status = "approved"
        _notify(db, signup.user_id, "signup", "活动报名已通过",
                f"《{post.title}》的报名已通过。" +
                (f" 时间：{activity.start_at}" if activity and activity.start_at else ""),
                f"/post/{post.id}")
        if activity and activity.quota and activity.signup_count >= activity.quota:
            post.status = STATUS_CLOSED          # 名额满自动结束
    elif action == "reject":
        signup.status = "rejected"
        _notify(db, signup.user_id, "signup", "活动报名未通过",
                f"《{post.title}》的报名未通过。", f"/post/{post.id}")
    else:
        raise BizError(ERR_STATE, "审核动作需为 approve / reject")
    record(db, user.id, f"activity.{action}", f"signup:{signup.id}", "")
    db.commit()
    db.refresh(signup)
    return signup


def activity_signups(db: Session, user: User, post_id: int) -> list[ActivitySignup]:
    post = db.get(Post, post_id)
    if post is None:
        raise BizError(ERR_NOT_FOUND, "帖子不存在", http_status=404)
    if post.author_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只有发布者可以查看报名", http_status=403)
    return db.scalars(
        select(ActivitySignup).where(ActivitySignup.activity_post_id == post_id)
        .order_by(ActivitySignup.created_at.desc())
    ).all()


def activity_cancel(db: Session, user: User, signup_id: int) -> ActivitySignup:
    signup = db.get(ActivitySignup, signup_id)
    if signup is None:
        raise BizError(ERR_NOT_FOUND, "报名记录不存在", http_status=404)
    post = db.get(Post, signup.activity_post_id)
    if signup.user_id != user.id and user.role != "admin":
        raise BizError(ERR_FORBIDDEN, "只能取消自己的报名", http_status=403)
    if signup.status == "canceled":
        raise BizError(ERR_STATE, "该报名已取消")

    if signup.status == "approved":
        activity = db.scalar(select(Activity).where(Activity.post_id == signup.activity_post_id))
        if activity and activity.signup_count > 0:
            activity.signup_count -= 1
        if post and post.status == STATUS_CLOSED:
            post.status = "published"
    signup.status = "canceled"
    if post:
        _notify(db, post.author_id, "signup", "有同学取消活动报名",
                f"{user.nickname or user.username} 取消了《{post.title}》的报名。", f"/post/{post.id}")
    record(db, user.id, "activity.cancel", f"signup:{signup.id}", "")
    db.commit()
    db.refresh(signup)
    return signup
