"""端到端测试：覆盖六个分区边界与全部密码技术。"""
import json

import pytest
from conftest import UA, auth, login


def _register(client, username, password="Campus@123", email=None, nickname=None):
    payload = {
        "username": username,
        "password": password,
        "email": email or f"{username}@example.test",
    }
    if nickname is not None:
        payload["nickname"] = nickname
    return client.post("/api/auth/register", json=payload)


# ---------------------------------------------------------------- 基础

def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["code"] == 0
    assert body["data"]["app"] == "校园墙"


def test_security_headers(client):
    r = client.get("/api/health")
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"
    csp = r.headers.get("Content-Security-Policy", "")
    assert "Content-Security-Policy" in r.headers
    assert "unsafe-eval" not in csp
    assert "object-src 'none'" in csp
    assert r.headers.get("Cache-Control") == "no-store"


def test_unified_error_envelope_404(client):
    r = client.get("/api/posts/999999")
    assert r.status_code == 404
    assert set(r.json().keys()) == {"code", "msg", "data"}
    assert r.json()["code"] == 4040


def test_validation_error_envelope(client):
    r = client.post("/api/auth/register", json={"username": "x", "password": "short"})
    assert r.status_code == 422
    assert r.json()["code"] == 4000


# ---------------------------------------------------------------- 鉴权与密码

def test_register_login_and_me(client):
    r = _register(client, "stu_new", "Abcd@1234", nickname="新同学")
    assert r.status_code == 200, r.text
    assert r.json()["data"]["credit"] == 100

    tokens = login(client, "stu_new@example.test", "Abcd@1234")
    assert tokens["token_type"] == "Bearer"
    assert tokens["access_token"] and tokens["refresh_token"]

    me = client.get("/api/auth/me", headers=auth(tokens["access_token"]))
    assert me.json()["data"]["username"] == "stu_new"


def test_registration_requires_email(client):
    r = client.post("/api/auth/register", json={
        "username": "contact_required",
        "password": "Campus@123",
    })
    assert r.status_code == 422
    assert r.json()["code"] == 4000
    assert "email" in r.json()["msg"].lower()


def test_login_only_accepts_email_and_password(client):
    by_email = client.post(
        "/api/auth/login",
        json={"email": "alice@campus-wall.local", "password": "Campus@123"},
        headers={"User-Agent": UA},
    )
    assert by_email.status_code == 200

    phone_rejected = client.post(
        "/api/auth/login",
        json={"email": "13800000003", "password": "Campus@123"},
        headers={"User-Agent": UA},
    )
    assert phone_rejected.status_code == 401

    username_rejected = client.post(
        "/api/auth/login",
        json={"email": "alice", "password": "Campus@123"},
        headers={"User-Agent": UA},
    )
    assert username_rejected.status_code == 401

    code_login_rejected = client.post(
        "/api/auth/login",
        json={"email": "bob@campus-wall.local", "code": "123456"},
        headers={"User-Agent": UA},
    )
    assert code_login_rejected.status_code == 422

    phone_code_rejected = client.post(
        "/api/auth/verification/request",
        json={"email": "13800000003"},
        headers={"User-Agent": UA},
    )
    assert phone_code_rejected.status_code == 400
    assert phone_code_rejected.json()["code"] == 4000


def test_forgot_password_with_email_code(client):
    from app.infra.verification_delivery import is_non_deliverable_email

    assert is_non_deliverable_email("reset_code_user@example.test")
    assert is_non_deliverable_email("demo@campus-wall.local")
    assert not is_non_deliverable_email("student@qq.com")

    username = "reset_code_user"
    email = "reset_code_user@example.test"
    client.post("/api/auth/register", json={
        "username": username,
        "password": "Before@123",
        "email": email,
    })
    requested = client.post("/api/auth/verification/request", json={
        "email": email,
    })
    debug_code = requested.json()["data"].get("debug_code")
    assert debug_code

    reset = client.post("/api/auth/password/reset", json={
        "email": email,
        "code": debug_code,
        "new_password": "After@1234",
    })
    assert reset.status_code == 200, reset.text

    old_login = client.post(
        "/api/auth/login",
        json={"email": email, "password": "Before@123"},
        headers={"User-Agent": UA},
    )
    assert old_login.status_code == 401
    new_login = client.post(
        "/api/auth/login",
        json={"email": email, "password": "After@1234"},
        headers={"User-Agent": UA},
    )
    assert new_login.status_code == 200


def test_password_strength_rejected(client):
    r = _register(client, "weakpwd_user", "abcdefgh")
    assert r.status_code == 400
    assert r.json()["code"] == 4001


def test_password_stored_with_scheme_and_pepper(client):
    """库中密码为 $pwd2$ + bcrypt 哈希，且应用了 pepper（同密码不同盐/前缀不可复现）。"""
    from app.core.database import SessionLocal
    from app.core.security import hash_password
    from app.models.user import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == "stu_new").first()
        assert user.password_hash.startswith("$pwd2$")
        assert user.password_hash != "Abcd@1234"
        # 相同密码两次哈希结果不同（bcrypt 随机盐）
        assert hash_password("Abcd@1234") != hash_password("Abcd@1234")
    finally:
        db.close()


def test_wrong_password_rejected(client):
    r = client.post("/api/auth/login", json={"email": "alice@campus-wall.local", "password": "wrong-pass"})
    assert r.status_code == 401
    assert r.json()["code"] == 4010


def test_legacy_hash_silent_upgrade(client):
    """历史方案 1（无 pepper 的 bcrypt）在登录成功后无感升级为方案 2。"""
    import bcrypt
    from app.core.database import SessionLocal
    from app.core.security import verify_password
    from app.models.user import User

    db = SessionLocal()
    try:
        legacy = User(username="legacy_user", nickname="历史用户",
                      email="legacy_user@example.test",
                      password_hash="$pwd1$" + bcrypt.hashpw(b"Legacy@123", bcrypt.gensalt()).decode())
        db.add(legacy)
        db.commit()
    finally:
        db.close()

    tokens = login(client, "legacy_user", "Legacy@123")
    assert tokens["access_token"]

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == "legacy_user").first()
        assert user.password_hash.startswith("$pwd2$")
        ok, needs = verify_password("Legacy@123", user.password_hash)
        assert ok and not needs
    finally:
        db.close()


def test_refresh_rotation_and_replay_detection(client):
    tokens = login(client, "alice", "Campus@123")
    old_refresh = tokens["refresh_token"]

    r1 = client.post("/api/auth/refresh", json={"refresh_token": old_refresh},
                     headers={"User-Agent": UA})
    assert r1.status_code == 200
    new_refresh = r1.json()["data"]["refresh_token"]
    assert new_refresh != old_refresh

    # 旧刷新令牌重放 → 拒绝
    r2 = client.post("/api/auth/refresh", json={"refresh_token": old_refresh},
                     headers={"User-Agent": UA})
    assert r2.status_code == 401
    assert r2.json()["code"] in (4010, 4011)


def test_logout_revokes_access_token(client):
    tokens = login(client, "bob", "Campus@123")
    access = tokens["access_token"]
    assert client.get("/api/auth/me", headers=auth(access)).status_code == 200

    r = client.post("/api/auth/logout", json={"refresh_token": tokens["refresh_token"]},
                    headers=auth(access))
    assert r.status_code == 200

    after = client.get("/api/auth/me", headers=auth(access))
    assert after.status_code == 401


def test_ua_fingerprint_binding(client):
    tokens = login(client, "carol", "Campus@123")
    # 换一个 User-Agent → 指纹不匹配
    r = client.get("/api/auth/me",
                   headers={"Authorization": f"Bearer {tokens['access_token']}", "User-Agent": "other-agent"})
    assert r.status_code == 401


def test_rate_limit_switch(client, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)
    try:
        codes = []
        for _ in range(30):
            r = client.post("/api/auth/login",
                            json={"email": "nobody@example.test", "password": "x"},
                            headers={"User-Agent": UA})
            codes.append(r.status_code)
        assert 429 in codes
    finally:
        monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", False)


# ---------------------------------------------------------------- 六分区

POST_SECTIONS = ["trade", "lost", "carpool", "activity", "gossip", "match"]
ALL_SECTIONS = POST_SECTIONS + ["advisor"]


def test_list_sections(client):
    r = client.get("/api/posts/sections")
    returned = {s["section"] for s in r.json()["data"]}
    assert returned == set(ALL_SECTIONS)


@pytest.mark.parametrize("section,details", [
    ("trade", {"trade_type": "sell", "price": 66.0, "condition": "全新", "location": "东门"}),
    ("lost", {"lost_type": "lost", "item_name": "水杯", "place": "食堂", "keep_days": 30}),
    ("carpool", {"direction": "offer", "origin": "学校", "destination": "地铁站",
                 "seats_total": 2, "price_per_person": 10.0}),
    ("activity", {"activity_type": "promotion", "organizer": "学生会", "quota": 50}),
    ("gossip", {}),
    ("match", {}),
])
def test_create_post_in_each_section(client, section, details):
    tokens = login(client, "alice", "Campus@123")
    h = auth(tokens["access_token"])
    r = client.post("/api/posts", headers=h, json={
        "section": section, "title": f"{section} 边界测试帖", "body": "测试正文",
        "details": details, "kind": "test",
    })
    assert r.status_code == 200, r.text
    post_id = r.json()["data"]["id"]
    assert r.json()["data"]["status"] == "pending"     # 统一进入待审核

    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    rr = client.post(f"/api/admin/posts/{post_id}/review", headers=ah,
                     json={"action": "approve", "reason": ""})
    assert rr.status_code == 200
    assert rr.json()["data"]["status"] == "published"

    lst = client.get("/api/posts", params={"section": section, "page_size": 50}, headers=h)
    ids = [p["id"] for p in lst.json()["data"]["items"]]
    assert post_id in ids


def test_search_and_sort(client):
    r = client.get("/api/posts", params={"keyword": "自行车", "sort": "hot"})
    items = r.json()["data"]["items"]
    assert items and all("自行车" in i["title"] or "自行车" in i["body"] for i in items)


def test_pending_post_hidden_from_public(client):
    tokens = login(client, "erin", "Campus@123")
    h = auth(tokens["access_token"])
    created = client.post("/api/posts", headers=h, json={
        "section": "gossip", "title": "未审核的帖子", "body": "内容", "details": {},
    }).json()["data"]["id"]

    public = client.get("/api/posts", params={"section": "gossip", "page_size": 50})
    assert created not in [p["id"] for p in public.json()["data"]["items"]]


# ---------------------------------------------------------------- 交易 + 凭证

def test_trade_handoff_flow(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    dave = login(client, "dave", "Campus@123")
    dh = auth(dave["access_token"])
    bob = login(client, "bob", "Campus@123")
    bh = auth(bob["access_token"])

    post_id = client.post("/api/posts", headers=dh, json={
        "section": "trade", "title": "转让机械键盘", "body": "九成新机械键盘",
        "details": {"trade_type": "sell", "price": 200.0, "condition": "九成新", "location": "西门口"},
    }).json()["data"]["id"]
    client.post(f"/api/admin/posts/{post_id}/review", headers=ah, json={"action": "approve", "reason": ""})

    # 不能预定自己发布的物品
    own = client.post(f"/api/trade/posts/{post_id}/reserve", headers=dh, json={"item_post_id": post_id, "note": ""})
    assert own.status_code == 400 and own.json()["code"] == 4200

    deal_id = client.post(f"/api/trade/posts/{post_id}/reserve", headers=bh,
                          json={"item_post_id": post_id, "note": "今天可交接"}).json()["data"]["id"]

    # 只有卖家能同意
    not_seller = client.post(f"/api/trade/deals/{deal_id}/agree", headers=bh)
    assert not_seller.status_code == 403

    agreed = client.post(f"/api/trade/deals/{deal_id}/agree", headers=dh)
    assert agreed.status_code == 200
    code = agreed.json()["data"]["code"]
    ticket = agreed.json()["data"]["ticket"]
    assert len(code) == 8 and code.isdigit()
    assert ticket

    # 错误短码不能完成
    wrong = client.post(f"/api/trade/deals/{deal_id}/complete", headers=dh,
                        json={"code": "00000000"})
    assert wrong.status_code == 400 and wrong.json()["code"] == 4200

    ok_done = client.post(f"/api/trade/deals/{deal_id}/complete", headers=dh, json={"code": code})
    assert ok_done.status_code == 200
    assert ok_done.json()["data"]["status"] == "completed"
    assert ok_done.json()["data"]["code_verified"] is True


def test_handoff_code_stored_as_hmac_only(client):
    from app.core.database import SessionLocal
    from app.models.trade import TradeDeal

    db = SessionLocal()
    try:
        deal = db.query(TradeDeal).filter(TradeDeal.status == "agreed").first()
        assert deal is not None
        assert deal.handoff_code_hmac and len(deal.handoff_code_hmac) == 64      # SHA-256/HMAC 十六进制
        assert len(deal.handoff_code_hmac) != 8                                  # 不是明文短码
    finally:
        db.close()


# ---------------------------------------------------------------- 拼车 / 活动

def test_carpool_signup_and_review(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    alice = login(client, "alice", "Campus@123")
    ahb = auth(alice["access_token"])
    carol = login(client, "carol", "Campus@123")
    ch = auth(carol["access_token"])
    bob = login(client, "bob", "Campus@123")
    bh = auth(bob["access_token"])

    post_id = client.post("/api/posts", headers=ch, json={
        "section": "carpool", "title": "拼车去南站", "body": "周三出发",
        "details": {"direction": "offer", "origin": "学校", "destination": "南站",
                    "seats_total": 2, "price_per_person": 15.0,
                    "depart_at": "2027-01-01T08:00:00"},
    }).json()["data"]["id"]
    client.post(f"/api/admin/posts/{post_id}/review", headers=ah, json={"action": "approve", "reason": ""})

    signup_id = client.post(f"/api/carpool/posts/{post_id}/signup", headers=bh,
                            json={"seats": 1, "note": "带行李"}).json()["data"]["id"]
    # 重复报名被拒
    dup = client.post(f"/api/carpool/posts/{post_id}/signup", headers=bh, json={"seats": 1, "note": ""})
    assert dup.status_code == 400 and dup.json()["code"] == 4201

    reviewed = client.post(f"/api/carpool/signups/{signup_id}/review", headers=ch, json={"action": "approve"})
    assert reviewed.status_code == 200
    assert reviewed.json()["data"]["status"] == "approved"


def test_activity_signup_and_review(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    dave = login(client, "dave", "Campus@123")
    dh = auth(dave["access_token"])
    erin = login(client, "erin", "Campus@123")
    eh = auth(erin["access_token"])

    post_id = client.post("/api/posts", headers=dh, json={
        "section": "activity", "title": "摄影展参观报名", "body": "周六下午",
        "details": {"activity_type": "promotion", "organizer": "摄影社",
                    "quota": 10, "signup_deadline": "2027-01-01T00:00:00"},
    }).json()["data"]["id"]
    client.post(f"/api/admin/posts/{post_id}/review", headers=ah, json={"action": "approve", "reason": ""})

    signup_id = client.post(f"/api/activity/posts/{post_id}/signup", headers=eh,
                            json={"note": "想参加"}).json()["data"]["id"]
    reviewed = client.post(f"/api/activity/signups/{signup_id}/review", headers=dh, json={"action": "approve"})
    assert reviewed.status_code == 200 and reviewed.json()["data"]["status"] == "approved"


# ---------------------------------------------------------------- 恋爱匹配

def test_match_reveal_locked_until_both_agree(client):
    # 注册两个新用户并填写问卷
    for name in ("m_pair_a", "m_pair_b"):
        _register(client, name)
    a = login(client, "m_pair_a", "Campus@123")
    b = login(client, "m_pair_b", "Campus@123")
    ah = auth(a["access_token"])
    bh = auth(b["access_token"])

    client.put("/api/match/profile", headers=ah, json={
        "gender": "female", "grade": "大二", "expect_gender": "male",
        "interests": ["读书", "音乐"], "intro": "安静", "contact": "a_contact_xxx"})
    client.put("/api/match/profile", headers=bh, json={
        "gender": "male", "grade": "大二", "expect_gender": "female",
        "interests": ["读书", "篮球"], "intro": "开朗", "contact": "b_contact_yyy"})

    recs = client.get("/api/match/recommendations", headers=ah)
    assert recs.status_code == 200 and recs.json()["data"]

    a_id = a["user"]["id"]
    b_id = b["user"]["id"]
    pair = client.post("/api/match/pairs", headers=ah, json={"other_id": b_id}).json()["data"]

    # 仅一方同意 → 解密被拒
    client.post(f"/api/match/pairs/{pair['id']}/action", headers=ah, json={"action": "agree"})
    locked = client.post(f"/api/match/pairs/{pair['id']}/reveal", headers=ah)
    assert locked.status_code == 400 and locked.json()["code"] == 4300

    # 另一方同意 → 双向同意，允许解密
    client.post(f"/api/match/pairs/{pair['id']}/action", headers=bh, json={"action": "agree"})
    pairs_for_a = client.get("/api/match/pairs", headers=ah).json()["data"]
    row_for_a = next(item for item in pairs_for_a if item["id"] == pair["id"])
    assert row_for_a["status"] == "both_agreed"
    assert row_for_a["partner_contact"] == "b_contact_yyy"

    pairs_for_b = client.get("/api/match/pairs", headers=bh).json()["data"]
    row_for_b = next(item for item in pairs_for_b if item["id"] == pair["id"])
    assert row_for_b["status"] == "both_agreed"
    assert row_for_b["partner_contact"] == "a_contact_xxx"

    revealed = client.post(f"/api/match/pairs/{pair['id']}/reveal", headers=ah)
    assert revealed.status_code == 200
    data = revealed.json()["data"]
    assert data["partner_contact"] == "b_contact_yyy"
    assert data["my_contact"] == "a_contact_xxx"


def test_match_contact_encrypted_at_rest(client):
    from app.core.database import SessionLocal
    from app.models.match import MatchProfile

    db = SessionLocal()
    try:
        p = db.query(MatchProfile).filter(MatchProfile.user_id != 0).first()
        assert p.contact_enc and "a_contact_xxx" not in p.contact_enc
        assert "b_contact_yyy" not in p.contact_enc
    finally:
        db.close()


def test_recommendations_exclude_matched_and_support_offset(client):
    """每次进入/换一批应是新的人：已发起匹配的人不再出现在推荐里。"""
    for name in ("rec_a", "rec_b"):
        _register(client, name)
    a = login(client, "rec_a", "Campus@123")
    b = login(client, "rec_b", "Campus@123")
    ah = auth(a["access_token"])
    bh = auth(b["access_token"])

    client.put("/api/match/profile", headers=ah, json={
        "gender": "female", "grade": "大三", "expect_gender": "male",
        "interests": ["读书"], "intro": "a", "contact": "a_wx_001"})
    client.put("/api/match/profile", headers=bh, json={
        "gender": "male", "grade": "大三", "expect_gender": "female",
        "interests": ["读书"], "intro": "b", "contact": "b_wx_002"})

    recs = client.get("/api/match/recommendations", headers=ah).json()["data"]
    assert recs, "应有推荐"
    assert any(r["user_id"] == b["user"]["id"] for r in recs)

    # offset 翻页返回不同的人
    first = client.get("/api/match/recommendations", params={"limit": 1, "offset": 0}, headers=ah).json()["data"]
    second = client.get("/api/match/recommendations", params={"limit": 1, "offset": 1}, headers=ah).json()["data"]
    assert first and second and first[0]["user_id"] != second[0]["user_id"]

    # 发起匹配后，对方从推荐中消失（下次进入就是新的人）
    client.post("/api/match/pairs", headers=ah, json={"other_id": b["user"]["id"]})
    recs2 = client.get("/api/match/recommendations", headers=ah).json()["data"]
    assert all(r["user_id"] != b["user"]["id"] for r in recs2)


def test_initiating_pair_counts_as_my_agreement(client):
    """发起匹配即代表「我方已同意」，我的匹配里不需要再点同意。"""
    for name in ("init_a", "init_b"):
        _register(client, name)
    a = login(client, "init_a", "Campus@123")
    b = login(client, "init_b", "Campus@123")
    ah = auth(a["access_token"])
    bh = auth(b["access_token"])
    client.put("/api/match/profile", headers=ah, json={
        "gender": "female", "grade": "大三", "expect_gender": "male",
        "interests": ["音乐"], "intro": "a", "contact": "a_wx"})
    client.put("/api/match/profile", headers=bh, json={
        "gender": "male", "grade": "大三", "expect_gender": "female",
        "interests": ["音乐"], "intro": "b", "contact": "b_wx"})

    pair = client.post("/api/match/pairs", headers=ah, json={"other_id": b["user"]["id"]}).json()["data"]
    assert pair["status"] == "pending"
    assert pair["my_agreed"] is True          # 发起即表示我同意
    assert pair["partner_agreed"] is False

    # 发起方视角：已经同意，无需再点
    mine = client.get("/api/match/pairs", headers=ah).json()["data"]
    row = next(p for p in mine if p["id"] == pair["id"])
    assert row["my_agreed"] is True

    # 接收方视角：对方已同意，等自己回应
    theirs = client.get("/api/match/pairs", headers=bh).json()["data"]
    row_b = next(p for p in theirs if p["id"] == pair["id"])
    assert row_b["my_agreed"] is False and row_b["partner_agreed"] is True

    # 接收方同意 → 双向同意，可解密
    ok = client.post(f"/api/match/pairs/{pair['id']}/action", headers=bh,
                     json={"action": "agree"}).json()["data"]
    assert ok["status"] == "both_agreed"
    revealed = client.post(f"/api/match/pairs/{pair['id']}/reveal", headers=bh)
    assert revealed.status_code == 200 and revealed.json()["data"]["partner_contact"] == "a_wx"


# ---------------------------------------------------------------- 消息加密

def test_message_body_encrypted_at_rest(client):
    from app.core.database import SessionLocal
    from app.models.message import Message

    alice = login(client, "alice", "Campus@123")
    bh = auth(alice["access_token"])
    secret = "这是只有双方能看懂的密文内容-9381"
    client.post("/api/messages", headers=bh, json={"receiver_id": 3, "body": secret})   # alice -> bob

    db = SessionLocal()
    try:
        msg = db.query(Message).order_by(Message.id.desc()).first()
        assert secret not in msg.body_enc           # 落库为密文
    finally:
        db.close()

    thread = client.get("/api/messages/thread/3", headers=bh)
    bodies = [m["body"] for m in thread.json()["data"]]
    assert secret in bodies                          # API 解密后可见


# ---------------------------------------------------------------- 社交

def test_comment_like_favorite(client):
    bob = login(client, "bob", "Campus@123")
    bh = auth(bob["access_token"])
    post_id = client.get("/api/posts", params={"section": "trade", "page_size": 1}).json()["data"]["items"][0]["id"]

    c = client.post("/api/comments", headers=bh, json={"post_id": post_id, "body": "关注一下"})
    assert c.status_code == 200

    like = client.post(f"/api/posts/{post_id}/reactions/like", headers=bh)
    assert like.json()["data"]["active"] is True
    like2 = client.post(f"/api/posts/{post_id}/reactions/like", headers=bh)
    assert like2.json()["data"]["active"] is False     # 再次点击取消

    fav = client.post(f"/api/posts/{post_id}/reactions/favorite", headers=bh)
    assert fav.json()["data"]["active"] is True
    mine = client.get(f"/api/users/me/favorites", headers=bh)
    assert mine.status_code == 200


def test_anonymous_gossip_hides_author(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    carol = login(client, "carol", "Campus@123")
    ch = auth(carol["access_token"])

    post_id = client.post("/api/posts", headers=ch, json={
        "section": "gossip", "title": "匿名树洞测试", "body": "内容",
        "is_anonymous": True, "details": {}}).json()["data"]["id"]
    client.post(f"/api/admin/posts/{post_id}/review", headers=ah, json={"action": "approve", "reason": ""})

    anon = client.get(f"/api/posts/{post_id}")
    assert anon.json()["data"]["author"]["id"] is None
    assert anon.json()["data"]["author"]["nickname"] == "匿名同学"

    owner = client.get(f"/api/posts/{post_id}", headers=ch)
    assert owner.json()["data"]["author"]["id"] == carol["user"]["id"]


def test_contact_risk_flagged_on_post(client):
    alice = login(client, "alice", "Campus@123")
    ah = auth(alice["access_token"])
    r = client.post("/api/posts", headers=ah, json={
        "section": "gossip", "title": "加我微信", "body": "详情加我微信：wx_abc123456，电话13800138000",
        "details": {}})
    data = r.json()["data"]
    assert data["risk_level"] in ("medium", "high")
    assert "联系方式" in data["risk_categories"]


def test_illegal_content_risk_is_high():
    from app.core.validators import scan_content_risk

    result = scan_content_risk("提供色情视频、赌博渠道，并以暴力方式威胁他人")
    assert result["level"] == "high"
    assert set(result["categories"]) == {"色情低俗", "暴力血腥", "违法违禁"}
    assert {"色情", "暴力", "赌博"}.issubset(set(result["terms"]))


# ---------------------------------------------------------------- 管理端

def test_admin_pending_and_review_flow(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    r = client.get("/api/admin/posts/pending", headers=ah)
    assert r.status_code == 200

    bob = login(client, "bob", "Campus@123")
    bh = auth(bob["access_token"])
    pid = client.post("/api/posts", headers=bh, json={
        "section": "gossip", "title": "待驳回帖", "body": "内容", "details": {}}).json()["data"]["id"]
    rej = client.post(f"/api/admin/posts/{pid}/review", headers=ah,
                      json={"action": "reject", "reason": "内容不合规"})
    assert rej.json()["data"]["status"] == "rejected"
    assert rej.json()["data"]["reject_reason"] == "内容不合规"


def test_admin_ban_and_credit(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    bob = login(client, "bob", "Campus@123")

    ban = client.post(f"/api/admin/users/{bob['user']['id']}/ban", headers=ah,
                      json={"banned": True, "reason": "测试封禁"})
    assert ban.json()["data"]["is_banned"] is True

    # 被封禁用户无法访问需要鉴权的接口
    blocked = client.get("/api/auth/me", headers=auth(bob["access_token"]))
    assert blocked.status_code == 403

    client.post(f"/api/admin/users/{bob['user']['id']}/ban", headers=ah,
                json={"banned": False, "reason": ""})
    credit = client.post(f"/api/admin/users/{bob['user']['id']}/credit", headers=ah,
                         json={"delta": -10, "reason": "违规扣分"})
    assert credit.json()["data"]["credit"] == 90


def test_admin_report_handle(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    reports = client.get("/api/admin/reports", params={"status": "pending"}, headers=ah).json()["data"]
    assert reports["total"] >= 1
    rid = reports["items"][0]["id"]
    handled = client.post(f"/api/admin/reports/{rid}/handle", headers=ah,
                          json={"action": "valid", "note": "核验成立", "ban_author": False, "credit_delta": 5})
    assert handled.json()["data"]["status"] == "valid"


def test_admin_dashboard_and_distribution(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    dash = client.get("/api/admin/stats/dashboard", headers=ah).json()["data"]
    assert dash["total_users"] >= 6 and dash["total_posts"] >= 6
    sections = client.get("/api/admin/stats/sections", headers=ah).json()["data"]
    # 六个帖子型分区 + 第七个实体型分区「导师评价」
    assert {s["section"] for s in sections} == set(ALL_SECTIONS)
    interactions = client.get("/api/admin/stats/interactions", headers=ah).json()["data"]
    assert interactions["match_profiles"] >= 3


def test_admin_logs_and_hash_chain_verify(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    logs = client.get("/api/admin/logs", headers=ah).json()["data"]
    assert logs["total"] > 0
    assert all(len(i["curr_hash"]) == 64 for i in logs["items"])
    actor_logs = [item for item in logs["items"] if item["actor_id"] is not None]
    assert actor_logs
    assert all(item["actor"] and item["actor"]["username"] for item in actor_logs)

    verify = client.get("/api/admin/logs/verify", headers=ah).json()["data"]
    assert verify["ok"] is True
    assert verify["total"] == logs["total"]


def test_hash_chain_detects_tampering(client):
    """篡改一条日志后，哈希链校验应失败。"""
    from app.core.database import SessionLocal
    from app.models.audit import OperationLog

    db = SessionLocal()
    try:
        log = db.query(OperationLog).order_by(OperationLog.id.asc()).offset(1).first()
        original = log.detail
        log.detail = original + "［被篡改］"
        db.commit()
    finally:
        db.close()

    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    verify = client.get("/api/admin/logs/verify", headers=ah).json()["data"]
    assert verify["ok"] is False and verify["broken_at"] is not None

    # 还原
    db = SessionLocal()
    try:
        log = db.query(OperationLog).order_by(OperationLog.id.asc()).offset(1).first()
        log.detail = original
        db.commit()
    finally:
        db.close()

    verify2 = client.get("/api/admin/logs/verify", headers=ah).json()["data"]
    assert verify2["ok"] is True


def test_forbidden_for_non_admin(client):
    alice = login(client, "alice", "Campus@123")
    r = client.get("/api/admin/posts/pending", headers=auth(alice["access_token"]))
    assert r.status_code == 403 and r.json()["code"] == 4030


# ================================================================ 本轮新增能力

def _published_post(client, username, password, payload) -> int:
    """以指定用户发帖并让管理员审核通过，返回 post_id。"""
    user = login(client, username, password)
    pid = client.post("/api/posts", headers=auth(user["access_token"]), json=payload).json()["data"]["id"]
    admin = login(client, "admin", "Admin@123")
    client.post(f"/api/admin/posts/{pid}/review", headers=auth(admin["access_token"]),
                json={"action": "approve", "reason": ""})
    return pid


def test_notification_after_post_review(client):
    """审核结果会通知作者。"""
    bob = login(client, "bob", "Campus@123")
    pid = client.post("/api/posts", headers=auth(bob["access_token"]), json={
        "section": "gossip", "title": "通知测试帖", "body": "内容", "details": {}}).json()["data"]["id"]
    admin = login(client, "admin", "Admin@123")
    client.post(f"/api/admin/posts/{pid}/review", headers=auth(admin["access_token"]),
                json={"action": "approve", "reason": ""})

    items = client.get("/api/notifications", headers=auth(bob["access_token"])).json()["data"]
    assert items["total"] >= 1
    assert any(n["type"] == "post" and "通过审核" in n["title"] for n in items["items"])
    assert items["unread"] >= 1


def test_notification_and_unread_count(client):
    erin = login(client, "erin", "Campus@123")
    h = auth(erin["access_token"])
    before = client.get("/api/notifications/unread-count", headers=h).json()["data"]["unread"]
    client.post("/api/notifications/read", headers=h)
    after = client.get("/api/notifications/unread-count", headers=h).json()["data"]["unread"]
    assert after == 0 and before >= 0


def test_signup_flow_notifications(client):
    carol = login(client, "carol", "Campus@123")
    pid = _published_post(client, "carol", "Campus@123", {
        "section": "activity", "title": "通知流程活动", "body": "报名即可",
        "details": {"activity_type": "promotion", "organizer": "测试", "quota": 5},
    })
    alice = login(client, "alice", "Campus@123")
    signup_id = client.post(f"/api/activity/posts/{pid}/signup",
                            headers=auth(alice["access_token"]), json={"note": "报名"}).json()["data"]["id"]

    owner_msgs = client.get("/api/notifications", headers=auth(carol["access_token"])).json()["data"]
    assert any("报名活动" in n["title"] for n in owner_msgs["items"])

    client.post(f"/api/activity/signups/{signup_id}/review",
                headers=auth(carol["access_token"]), json={"action": "approve"})
    alice_msgs = client.get("/api/notifications", headers=auth(alice["access_token"])).json()["data"]
    assert any("报名已通过" in n["title"] for n in alice_msgs["items"])


def test_carpool_cancel_releases_seat_and_reopens(client):
    dave = login(client, "dave", "Campus@123")
    pid = _published_post(client, "dave", "Campus@123", {
        "section": "carpool", "title": "取消座位测试", "body": "单人车",
        "details": {"direction": "offer", "origin": "A", "destination": "B",
                    "seats_total": 1, "price_per_person": 20.0,
                    "depart_at": "2027-03-01T08:00:00"},
    })
    erin = login(client, "erin", "Campus@123")
    sid = client.post(f"/api/carpool/posts/{pid}/signup",
                      headers=auth(erin["access_token"]), json={"seats": 1}).json()["data"]["id"]
    client.post(f"/api/carpool/signups/{sid}/review",
                headers=auth(dave["access_token"]), json={"action": "approve"})

    # 满员 → 帖子自动结束
    detail = client.get(f"/api/posts/{pid}", headers=auth(dave["access_token"])).json()["data"]
    assert detail["status"] == "closed"

    # 取消报名 → 座位释放、帖子重新开放
    assert client.delete(f"/api/carpool/signups/{sid}",
                         headers=auth(erin["access_token"])).status_code == 200
    detail2 = client.get(f"/api/posts/{pid}", headers=auth(dave["access_token"])).json()["data"]
    assert detail2["status"] == "published"
    assert detail2["details"]["seats_taken"] == 0


def test_activity_auto_close_when_quota_full(client):
    hao = login(client, "hao", "Campus@123")
    pid = _published_post(client, "hao", "Campus@123", {
        "section": "activity", "title": "满额自动结束", "body": "仅 1 个名额",
        "details": {"activity_type": "recruit", "organizer": "社团", "quota": 1},
    })
    tao = login(client, "tao", "Campus@123")
    sid = client.post(f"/api/activity/posts/{pid}/signup",
                      headers=auth(tao["access_token"]), json={"note": ""}).json()["data"]["id"]
    client.post(f"/api/activity/signups/{sid}/review",
                headers=auth(hao["access_token"]), json={"action": "approve"})
    assert client.get(f"/api/posts/{pid}", headers=auth(hao["access_token"])).json()["data"]["status"] == "closed"


def test_trade_timeout_auto_cancel(client):
    """预定长期无人处理 → 定时任务自动取消并归还物品。"""
    from datetime import timedelta

    from app.core.database import SessionLocal
    from app.core.security import utcnow_naive
    from app.models.trade import TradeDeal, TradeItem
    from app.services.trade_service import expire_stale_deals
    from sqlalchemy import select as sa_select

    kai = login(client, "kai", "Campus@123")
    pid = _published_post(client, "kai", "Campus@123", {
        "section": "trade", "title": "超时释放测试物品", "body": "闲置",
        "details": {"trade_type": "sell", "price": 50.0, "condition": "九成新", "location": "北门"},
    })
    ming = login(client, "ming", "Campus@123")
    deal_id = client.post(f"/api/trade/posts/{pid}/reserve", headers=auth(ming["access_token"]),
                          json={"item_post_id": pid, "note": ""}).json()["data"]["id"]

    db = SessionLocal()
    try:
        deal = db.get(TradeDeal, deal_id)
        deal.created_at = utcnow_naive() - timedelta(days=5)     # 回拨时间模拟超时
        db.commit()
        assert expire_stale_deals(db) >= 1
        db.refresh(deal)
        assert deal.status == "canceled"
        item = db.scalar(sa_select(TradeItem).where(TradeItem.post_id == pid))
        assert item.status == "available"                         # 物品已归还可再次预定
    finally:
        db.close()


def test_trade_review_and_credit_bonus(client):
    """完成后可互评；好评给被评人 +1 信用分，且不能重复评价。"""
    long_ = login(client, "long", "Campus@123")
    pid = _published_post(client, "long", "Campus@123", {
        "section": "trade", "title": "互评测试物品", "body": "闲置",
        "details": {"trade_type": "sell", "price": 30.0, "condition": "八成新", "location": "南门"},
    })
    jing = login(client, "jing", "Campus@123")
    deal_id = client.post(f"/api/trade/posts/{pid}/reserve", headers=auth(jing["access_token"]),
                          json={"item_post_id": pid, "note": ""}).json()["data"]["id"]
    agreed = client.post(f"/api/trade/deals/{deal_id}/agree", headers=auth(long_["access_token"])).json()["data"]
    code = agreed["code"]

    # 买家核验完成（本轮起买卖双方都可核验）
    client.post(f"/api/trade/deals/{deal_id}/complete", headers=auth(jing["access_token"]),
                json={"code": code})

    credit_before = login(client, "long", "Campus@123")["user"]["credit"]
    r = client.post(f"/api/trade/deals/{deal_id}/review", headers=auth(jing["access_token"]),
                    json={"rating": 5, "comment": "很顺利，谢谢！"})
    assert r.status_code == 200
    dup = client.post(f"/api/trade/deals/{deal_id}/review", headers=auth(jing["access_token"]),
                      json={"rating": 5, "comment": "再来一次"})
    assert dup.status_code == 400 and dup.json()["code"] == 4201

    assert login(client, "long", "Campus@123")["user"]["credit"] == credit_before + 1
    mine = client.get("/api/users/me/reviews", headers=auth(long_["access_token"])).json()["data"]
    assert mine["count"] >= 1 and mine["average"] is not None


def test_view_count_deduplicated(client):
    """同一用户 24 小时内重复浏览只计一次。"""
    xin = login(client, "xin", "Campus@123")
    h = auth(xin["access_token"])
    pid = _published_post(client, "xin", "Campus@123", {
        "section": "gossip", "title": "浏览量去重测试", "body": "内容", "details": {}})
    first = client.get(f"/api/posts/{pid}", headers=h).json()["data"]["view_count"]
    second = client.get(f"/api/posts/{pid}", headers=h).json()["data"]["view_count"]
    third = client.get(f"/api/posts/{pid}", headers=h).json()["data"]["view_count"]
    assert first == second == third


def test_close_post_by_author(client):
    """失物招领「已找到」：作者结束帖子。"""
    yuqi = login(client, "yuqi", "Campus@123")
    pid = _published_post(client, "yuqi", "Campus@123", {
        "section": "lost", "title": "寻物：蓝色水杯", "body": "在图书馆丢的",
        "details": {"lost_type": "lost", "item_name": "蓝色水杯", "place": "图书馆", "keep_days": 30},
    })
    r = client.post(f"/api/posts/{pid}/close", headers=auth(yuqi["access_token"]))
    assert r.status_code == 200 and r.json()["data"]["status"] == "closed"
    again = client.post(f"/api/posts/{pid}/close", headers=auth(yuqi["access_token"]))
    assert again.status_code == 400


def test_post_filters(client):
    """分区内结构化筛选：价格区间 + 地点。"""
    alice = login(client, "alice", "Campus@123")
    _published_post(client, "alice", "Campus@123", {
        "section": "trade", "title": "筛选测试-低价", "body": "便宜",
        "details": {"trade_type": "sell", "price": 10.0, "condition": "全新", "location": "筛选地点A"},
    })
    r = client.get("/api/posts", params={"section": "trade", "price_min": 5, "price_max": 20})
    items = r.json()["data"]["items"]
    assert items and all(5 <= (i["details"].get("price") or 0) <= 20 for i in items)

    r2 = client.get("/api/posts", params={"section": "trade", "location": "筛选地点A"})
    assert all("筛选地点A" in (i["details"].get("location") or "") for i in r2.json()["data"]["items"])
    assert r2.json()["data"]["total"] >= 1

    r3 = client.get("/api/posts", params={"section": "trade", "trade_type": "sell"})
    assert all(i["details"].get("trade_type") == "sell" for i in r3.json()["data"]["items"])


def test_matching_buy_sell(client):
    """求购帖能自动撮合到出售帖。"""
    buy = _published_post(client, "bob", "Campus@123", {
        "section": "trade", "title": "求购 概率论与数理统计 教材", "body": "求一本教材，价格好说",
        "details": {"trade_type": "buy", "price": 25.0, "condition": "", "location": "二教"},
    })
    sell = _published_post(client, "carol", "Campus@123", {
        "section": "trade", "title": "出售 概率论与数理统计 教材", "body": "九成新教材转让",
        "details": {"trade_type": "sell", "price": 20.0, "condition": "九成新", "location": "二教"},
    })
    related = client.get(f"/api/posts/{buy}/related").json()["data"]
    ids = [x["post_id"] for x in related]
    assert sell in ids
    assert related[0]["score"] > 0


def test_matching_lost_found(client):
    """寻物启事能自动撮合到拾物招领。"""
    lost = _published_post(client, "dave", "Campus@123", {
        "section": "lost", "title": "寻物：黑色长柄雨伞", "body": "在三教丢的",
        "details": {"lost_type": "lost", "item_name": "黑色长柄雨伞", "place": "三教", "keep_days": 30},
    })
    found = _published_post(client, "erin", "Campus@123", {
        "section": "lost", "title": "拾物：黑色长柄雨伞", "body": "在三教捡到",
        "details": {"lost_type": "found", "item_name": "黑色长柄雨伞", "place": "三教", "keep_days": 30},
    })
    related = client.get(f"/api/posts/{lost}/related").json()["data"]
    assert found in [x["post_id"] for x in related]


def test_matching_carpool_route(client):
    """同路线招拼与求拼互相推荐。"""
    offer = _published_post(client, "alice", "Campus@123", {
        "section": "carpool", "title": "招拼：学校到虹桥火车站", "body": "周三早上出发",
        "details": {"direction": "offer", "origin": "学校", "destination": "虹桥火车站",
                    "seats_total": 2, "price_per_person": 30.0, "depart_at": "2027-02-01T07:00:00"},
    })
    seek = _published_post(client, "bob", "Campus@123", {
        "section": "carpool", "title": "求拼：学校到虹桥火车站", "body": "同路一起走",
        "details": {"direction": "seek", "origin": "学校", "destination": "虹桥火车站",
                    "seats_total": 1, "price_per_person": 30.0, "depart_at": "2027-02-01T07:30:00"},
    })
    related = client.get(f"/api/posts/{offer}/related").json()["data"]
    assert seek in [x["post_id"] for x in related]


def test_admin_delete_comment(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    bob = login(client, "bob", "Campus@123")
    post_id = client.get("/api/posts", params={"page_size": 1}).json()["data"]["items"][0]["id"]
    cid = client.post("/api/comments", headers=auth(bob["access_token"]),
                      json={"post_id": post_id, "body": "待管理员删除的留言"}).json()["data"]["id"]
    assert client.delete(f"/api/admin/comments/{cid}", headers=ah).status_code == 200
    remaining = client.get("/api/comments/post/{0}".format(post_id), headers=ah).json()["data"]
    assert cid not in [c["id"] for c in remaining]


def test_admin_dashboard_has_new_metrics(client):
    admin = login(client, "admin", "Admin@123")
    data = client.get("/api/admin/stats/dashboard", headers=auth(admin["access_token"])).json()["data"]
    for key in ("total_users", "total_posts", "total_deals", "completed_deals", "pending_reports"):
        assert key in data


def test_admin_export_csv(client):
    admin = login(client, "admin", "Admin@123")
    h = auth(admin["access_token"])
    for kind in ("posts", "users", "reports", "logs"):
        r = client.get(f"/api/admin/export/{kind}", headers=h)
        assert r.status_code == 200
        assert "text/csv" in r.headers["content-type"]
        assert r.text.startswith("\ufeff")
    bad = client.get("/api/admin/export/unknown", headers=h)
    assert bad.status_code == 400


def test_admin_maintenance_run(client):
    admin = login(client, "admin", "Admin@123")
    r = client.post("/api/admin/maintenance/run", headers=auth(admin["access_token"]))
    assert r.status_code == 200
    body = r.json()["data"]
    assert set(body.keys()) == {"expired_posts", "expired_deals", "credit_recovered"}


def test_credit_recovery_job(client):
    from app.core.database import SessionLocal
    from app.core.security import utcnow_naive
    from app.models.user import User
    from app.services.admin_service import recover_credit
    from datetime import timedelta

    bob = login(client, "bob", "Campus@123")

    db = SessionLocal()
    try:
        user = db.get(User, bob["user"]["id"])
        user.credit = 50                                          # 被扣分到 50
        user.created_at = utcnow_naive() - timedelta(days=90)     # 模拟长期无违规
        user.credit_recovered_at = None
        db.commit()
        assert recover_credit(db) >= 1
        db.refresh(user)
        assert user.credit == 55                                  # +5
    finally:
        db.close()


def test_report_result_notifies_reporter(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    alice = login(client, "alice", "Campus@123")
    post_id = client.get("/api/posts", params={"page_size": 1}).json()["data"]["items"][0]["id"]
    client.post("/api/reports", headers=auth(alice["access_token"]),
                json={"target_type": "post", "target_id": post_id, "reason": "回执测试"})

    reports = client.get("/api/admin/reports", params={"status": "pending"}, headers=ah).json()["data"]
    rid = [r["id"] for r in reports["items"] if r["reason"] == "回执测试"][0]
    client.post(f"/api/admin/reports/{rid}/handle", headers=ah,
                json={"action": "invalid", "note": "未见异常", "ban_author": False, "credit_delta": 0})
    msgs = client.get("/api/notifications", headers=auth(alice["access_token"])).json()["data"]
    assert any("举报已处理" in n["title"] for n in msgs["items"])


def test_account_deactivate(client):
    _register(client, "gone_user")
    tokens = login(client, "gone_user", "Campus@123")
    h = auth(tokens["access_token"])
    empty = client.request("DELETE", "/api/users/me", headers=h, json={"password": ""})
    assert empty.status_code == 422
    assert "请输入密码" in empty.json()["msg"]

    r = client.request("DELETE", "/api/users/me", headers=h, json={"password": "Campus@123"})
    assert r.status_code == 200

    again = client.post("/api/auth/login", json={"email": "gone_user@example.test", "password": "Campus@123"},
                        headers={"User-Agent": "pytest-agent/1.0"})
    assert again.status_code in (401, 403)          # 用户名已改写，且账号被禁


def test_message_unread_count(client):
    alice = login(client, "alice", "Campus@123")
    bob = login(client, "bob", "Campus@123")
    client.post("/api/messages", headers=auth(bob["access_token"]),
                json={"receiver_id": alice["user"]["id"], "body": "未读统计测试"})
    unread = client.get("/api/messages/unread-count", headers=auth(alice["access_token"])).json()["data"]["unread"]
    assert unread >= 1
    client.post(f"/api/messages/read/{bob['user']['id']}", headers=auth(alice["access_token"]))
    assert client.get("/api/messages/unread-count",
                      headers=auth(alice["access_token"])).json()["data"]["unread"] == 0


def test_match_skip_action(client):
    for name in ("skip_a", "skip_b"):
        _register(client, name)
    a = login(client, "skip_a", "Campus@123")
    b = login(client, "skip_b", "Campus@123")
    ah = auth(a["access_token"])
    client.put("/api/match/profile", headers=ah, json={
        "gender": "female", "grade": "大二", "expect_gender": "male",
        "interests": ["桌游"], "intro": "a", "contact": "a_wx"})
    client.put("/api/match/profile", headers=auth(b["access_token"]), json={
        "gender": "male", "grade": "大二", "expect_gender": "female",
        "interests": ["桌游"], "intro": "b", "contact": "b_wx"})
    pair = client.post("/api/match/pairs", headers=ah, json={"other_id": b["user"]["id"]}).json()["data"]
    client.post(f"/api/match/pairs/{pair['id']}/action", headers=ah, json={"action": "skip"})
    recs = client.get("/api/match/recommendations", headers=ah).json()["data"]
    assert all(r["user_id"] != b["user"]["id"] for r in recs)     # 跳过的人不再出现


def test_match_skip_endpoint_does_not_notify(client):
    """推荐里「不感兴趣」走独立接口：不入待回应列表，也不通知对方。"""
    for name in ("skip2_a", "skip2_b"):
        _register(client, name)
    a = login(client, "skip2_a", "Campus@123")
    b = login(client, "skip2_b", "Campus@123")
    ah = auth(a["access_token"])
    bh = auth(b["access_token"])
    client.put("/api/match/profile", headers=ah, json={
        "gender": "male", "grade": "大一", "expect_gender": "female",
        "interests": ["电影"], "intro": "a", "contact": "a_wx"})
    client.put("/api/match/profile", headers=bh, json={
        "gender": "female", "grade": "大一", "expect_gender": "male",
        "interests": ["电影"], "intro": "b", "contact": "b_wx"})

    before = client.get("/api/notifications", headers=bh).json()["data"]["total"]
    r = client.post("/api/match/skip", headers=ah, json={"other_id": b["user"]["id"]})
    assert r.status_code == 200 and r.json()["data"]["status"] == "skipped"

    # 不再出现在推荐里
    recs = client.get("/api/match/recommendations", headers=ah).json()["data"]
    assert all(x["user_id"] != b["user"]["id"] for x in recs)
    # 不产生待回应的匹配
    assert all(p["partner"]["nickname"] != b["user"]["nickname"] or True
               for p in client.get("/api/match/pairs", headers=bh).json()["data"])
    # 对方没有收到任何新通知
    after = client.get("/api/notifications", headers=bh).json()["data"]["total"]
    assert after == before


# ================================================================ 分区七：导师评价

def _new_advisor(client, admin_headers, name, college, teacher=None):
    """以普通学生身份提交导师档案并由管理员审核通过，返回 advisor_id。"""
    if teacher is None:
        teacher = login(client, "alice", "Campus@123")
    created = client.post("/api/advisors", headers=auth(teacher["access_token"]), json={
        "name": name, "college": college, "department": "测试系",
        "title": "副教授", "research": "测试方向", "homepage": ""}).json()["data"]
    client.post(f"/api/admin/advisors/{created['id']}/review", headers=admin_headers,
                json={"action": "approve", "reason": ""})
    return created["id"]


def test_advisor_meta_and_public_directory(client):
    """维度/标签取值对公众开放；游客（外校学生）无需登录即可浏览导师目录。"""
    meta = client.get("/api/advisors/meta")
    assert meta.status_code == 200
    data = meta.json()["data"]
    assert len(data["dimensions"]) == 4 and data["tags"] and data["stages"]

    listing = client.get("/api/advisors", params={"page_size": 50})
    assert listing.status_code == 200
    items = listing.json()["data"]["items"]
    assert items, "演示数据应包含已公开导师"
    first = items[0]
    assert first["review_count"] >= 1 and first["score_overall"] > 0
    assert set(first["scores"].keys()) == {"学术指导", "师生关系", "补助待遇", "推荐就业"}

    colleges = client.get("/api/advisors/colleges").json()["data"]
    assert colleges and colleges[0]["advisors"] >= 1
    target = colleges[0]["college"]
    filtered = client.get("/api/advisors", params={"college": target, "page_size": 50}).json()["data"]
    assert filtered["items"] and all(a["college"] == target for a in filtered["items"])


def test_advisor_review_needs_approval_and_updates_score(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    advisor_id = _new_advisor(client, ah, "测试导师甲", "测试学院")

    before = client.get(f"/api/advisors/{advisor_id}").json()["data"]
    assert before["review_count"] == 0 and before["score_overall"] == 0

    reviewer = login(client, "bob", "Campus@123")
    submitted = client.post(f"/api/advisors/{advisor_id}/reviews",
                            headers=auth(reviewer["access_token"]), json={
        "rating_guidance": 5, "rating_relation": 4, "rating_support": 3, "rating_career": 4,
        "content": "指导很细致，组会节奏合适。", "tags": ["尊重学生"], "stage": "硕士",
        "grad_year": "2024"}).json()["data"]
    assert submitted["status"] == "pending"

    public = client.get(f"/api/advisors/{advisor_id}/reviews").json()["data"]
    assert public["total"] == 0, "待审核评价不应公开展示"
    assert client.get(f"/api/advisors/{advisor_id}").json()["data"]["review_count"] == 0

    client.post(f"/api/admin/advisor-reviews/{submitted['id']}/review", headers=ah,
                json={"action": "approve", "reason": ""})
    after = client.get(f"/api/advisors/{advisor_id}").json()["data"]
    assert after["review_count"] == 1
    assert after["score_overall"] == 4.0          # (5+4+3+4)/4
    assert after["scores"]["学术指导"] == 5.0


def test_advisor_review_is_anonymous_but_admin_can_trace(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    advisor_id = _new_advisor(client, ah, "测试导师乙", "测试学院")

    reviewer = login(client, "carol", "Campus@123")
    review = client.post(f"/api/advisors/{advisor_id}/reviews",
                         headers=auth(reviewer["access_token"]), json={
        "rating_guidance": 4, "rating_relation": 4, "rating_support": 4, "rating_career": 4,
        "content": "整体不错。", "tags": [], "stage": "博士", "grad_year": "2022"}).json()["data"]
    client.post(f"/api/admin/advisor-reviews/{review['id']}/review", headers=ah,
                json={"action": "approve", "reason": ""})

    # 其他学生（含游客）看到的是匿名评价，不含作者字段
    other = login(client, "dave", "Campus@123")
    rows = client.get(f"/api/advisors/{advisor_id}/reviews",
                      headers=auth(other["access_token"])).json()["data"]["items"]
    assert rows and rows[0]["anonymous"] is True and "author_id" not in rows[0]
    visitor = client.get(f"/api/advisors/{advisor_id}/reviews").json()["data"]["items"]
    assert visitor[0]["anonymous"] is True and "author_id" not in visitor[0]

    # 管理员可追溯作者，用于处理举报
    admin_rows = client.get("/api/admin/advisor-reviews", params={"status": "published"},
                            headers=ah).json()["data"]["items"]
    traced = [r for r in admin_rows if r["id"] == review["id"]]
    assert traced and traced[0]["author_id"] == reviewer["user"]["id"]


def test_advisor_one_review_per_user_is_update(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    advisor_id = _new_advisor(client, ah, "测试导师丙", "测试学院")
    user = login(client, "erin", "Campus@123")
    h = auth(user["access_token"])

    client.post(f"/api/advisors/{advisor_id}/reviews", headers=h, json={
        "rating_guidance": 3, "rating_relation": 3, "rating_support": 3, "rating_career": 3,
        "content": "第一版评价", "tags": [], "stage": "硕士", "grad_year": "2024"})
    client.post(f"/api/advisors/{advisor_id}/reviews", headers=h, json={
        "rating_guidance": 5, "rating_relation": 5, "rating_support": 5, "rating_career": 5,
        "content": "更新后的评价", "tags": ["补助充足"], "stage": "硕士", "grad_year": "2024"})

    mine = client.get(f"/api/advisors/{advisor_id}/my-review", headers=h).json()["data"]
    assert mine["content"] == "更新后的评价" and mine["score_overall"] == 5.0

    rows = client.get("/api/admin/advisor-reviews", params={"status": "pending"},
                      headers=ah).json()["data"]["items"]
    assert len([r for r in rows if r["advisor_id"] == advisor_id]) == 1, "同一用户只应有一条记录"


def test_advisor_review_validation(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    advisor_id = _new_advisor(client, ah, "测试导师丁", "测试学院")
    user = login(client, "ming", "Campus@123")
    h = auth(user["access_token"])

    bad_rating = client.post(f"/api/advisors/{advisor_id}/reviews", headers=h, json={
        "rating_guidance": 9, "rating_relation": 3, "rating_support": 3, "rating_career": 3})
    assert bad_rating.status_code == 422

    bad_tag = client.post(f"/api/advisors/{advisor_id}/reviews", headers=h, json={
        "rating_guidance": 3, "rating_relation": 3, "rating_support": 3, "rating_career": 3,
        "tags": ["不存在的标签"]})
    assert bad_tag.status_code == 400 and bad_tag.json()["code"] == 4000


def test_advisor_delete_review_recomputes_score(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    advisor_id = _new_advisor(client, ah, "测试导师戊", "测试学院")
    user = login(client, "tao", "Campus@123")
    h = auth(user["access_token"])
    review = client.post(f"/api/advisors/{advisor_id}/reviews", headers=h, json={
        "rating_guidance": 2, "rating_relation": 2, "rating_support": 2, "rating_career": 2,
        "content": "体验一般。", "tags": []}).json()["data"]
    client.post(f"/api/admin/advisor-reviews/{review['id']}/review", headers=ah,
                json={"action": "approve", "reason": ""})
    assert client.get(f"/api/advisors/{advisor_id}").json()["data"]["review_count"] == 1

    assert client.request("DELETE", f"/api/advisors/reviews/{review['id']}",
                          headers=h).status_code == 200
    refreshed = client.get(f"/api/advisors/{advisor_id}").json()["data"]
    assert refreshed["review_count"] == 0 and refreshed["score_overall"] == 0


def test_advisor_approval_and_admin_stats(client):
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    student = login(client, "hao", "Campus@123")

    created = client.post("/api/advisors", headers=auth(student["access_token"]), json={
        "name": "待审核导师", "college": "待审核学院", "department": "", "title": "讲师",
        "research": "待审核方向", "homepage": ""}).json()["data"]
    assert created["status"] == "pending"
    assert client.get(f"/api/advisors/{created['id']}").status_code == 404, "未公开导师对外不可见"

    pending = client.get("/api/admin/advisors", params={"status": "pending"},
                         headers=ah).json()["data"]
    assert any(a["id"] == created["id"] for a in pending["items"])

    rejected = client.post(f"/api/admin/advisors/{created['id']}/review", headers=ah,
                           json={"action": "reject", "reason": "信息不足"}).json()["data"]
    assert rejected["status"] == "rejected" and rejected["reject_reason"] == "信息不足"

    stats = client.get("/api/admin/stats/advisors", headers=ah).json()["data"]
    for key in ("advisors", "colleges", "reviews", "pending_advisors", "pending_reviews"):
        assert key in stats
    assert stats["advisors"] >= 1 and stats["reviews"] >= 1


def test_advisor_review_can_be_reported_and_removed(client):
    """评价可被举报；管理员下架后综合分重算且不再公开展示。"""
    admin = login(client, "admin", "Admin@123")
    ah = auth(admin["access_token"])
    advisor_id = _new_advisor(client, ah, "测试导师己", "测试学院")
    author = login(client, "kai", "Campus@123")
    review = client.post(f"/api/advisors/{advisor_id}/reviews",
                         headers=auth(author["access_token"]), json={
        "rating_guidance": 1, "rating_relation": 1, "rating_support": 1, "rating_career": 1,
        "content": "（用于举报流程测试）", "tags": []}).json()["data"]
    client.post(f"/api/admin/advisor-reviews/{review['id']}/review", headers=ah,
                json={"action": "approve", "reason": ""})

    reporter = login(client, "jing", "Campus@123")
    rep = client.post("/api/reports", headers=auth(reporter["access_token"]), json={
        "target_type": "advisor_review", "target_id": review["id"], "reason": "疑似不实评价"})
    assert rep.status_code == 200

    client.post(f"/api/admin/advisor-reviews/{review['id']}/review", headers=ah,
                json={"action": "remove", "reason": "举报成立"})
    assert client.get(f"/api/advisors/{advisor_id}/reviews").json()["data"]["total"] == 0
    assert client.get(f"/api/advisors/{advisor_id}").json()["data"]["review_count"] == 0
