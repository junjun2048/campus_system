"""模块独立构建，以及导师评价复用帖子链路的集成测试。"""
from uuid import uuid4

import pytest
from conftest import auth, login

from app.factory import create_application
from app.modules import available_modules


pytestmark = pytest.mark.integration


@pytest.mark.parametrize("module_key", available_modules())
def test_every_module_can_build_standalone_app(module_key):
    app = create_application(module_key)
    paths = set(app.openapi()["paths"])
    assert "/api/health" in paths
    assert app.state.module_key == module_key
    assert app.state.background_jobs is False


def test_standalone_app_only_mounts_selected_module():
    content_paths = set(create_application("content").openapi()["paths"])
    assert "/api/posts" in content_paths
    assert "/api/comments" in content_paths
    assert "/api/trade" not in content_paths

    account_paths = set(create_application("accounts").openapi()["paths"])
    assert "/api/auth/login" in account_paths
    assert "/api/users/me" in account_paths
    assert "/api/posts" not in account_paths


def test_advisor_profile_uses_generic_post_flow(client):
    admin = login(client, "admin", "Admin@123")
    teacher = login(client, "alice", "Campus@123")
    admin_headers = auth(admin["access_token"])
    teacher_headers = auth(teacher["access_token"])
    suffix = uuid4().hex[:8]
    college = f"模块测试学院{suffix}"

    created_response = client.post("/api/posts", headers=teacher_headers, json={
        "section": "advisor",
        "title": f"模块测试导师{suffix}",
        "body": "用于验证导师档案走通用帖子链路",
        "details": {
            "college": college,
            "department": "软件工程系",
            "academic_title": "副教授",
            "research": "软件体系结构",
            "homepage": "",
        },
    })
    assert created_response.status_code == 200, created_response.text
    created = created_response.json()["data"]
    assert created["section"] == "advisor"
    assert created["status"] == "pending"
    assert created["details"]["college"] == college

    approved = client.post(
        f"/api/admin/posts/{created['id']}/review",
        headers=admin_headers,
        json={"action": "approve", "reason": ""},
    )
    assert approved.status_code == 200
    assert approved.json()["data"]["status"] == "published"

    listing = client.get("/api/posts", params={"section": "advisor", "page_size": 50})
    assert created["id"] in {item["id"] for item in listing.json()["data"]["items"]}
    by_college = client.get("/api/posts", params={
        "section": "advisor", "college": college, "page_size": 50,
    }).json()["data"]
    assert by_college["total"] >= 1
    assert created["id"] in {item["id"] for item in by_college["items"]}
    assert all(item["details"].get("college") == college for item in by_college["items"])

    submitted = client.post(
        f"/api/posts/{created['id']}/advisor-reviews",
        headers=auth(login(client, "bob", "Campus@123")["access_token"]),
        json={
            "rating_guidance": 5,
            "rating_relation": 4,
            "rating_support": 3,
            "rating_career": 4,
            "content": "通用帖子链路评价",
            "tags": [],
            "stage": "硕士",
            "grad_year": "2025",
        },
    )
    assert submitted.status_code == 200, submitted.text
    review_id = submitted.json()["data"]["id"]

    reviewed = client.post(
        f"/api/admin/advisor-reviews/{review_id}/review",
        headers=admin_headers,
        json={"action": "approve", "reason": ""},
    )
    assert reviewed.status_code == 200

    reviews = client.get(f"/api/posts/{created['id']}/advisor-reviews")
    assert reviews.status_code == 200
    assert reviews.json()["data"]["total"] == 1

    generic_comment = client.post(
        "/api/comments",
        headers=auth(login(client, "carol", "Campus@123")["access_token"]),
        json={"post_id": created["id"], "body": "导师帖不应出现普通留言"},
    )
    assert generic_comment.status_code == 400
    assert "匿名评价" in generic_comment.json()["msg"]
    assert client.get(f"/api/comments/post/{created['id']}").json()["data"] == []


def test_carpool_offer_can_invite_complementary_seeker(client):
    admin = login(client, "admin", "Admin@123")
    alice = login(client, "alice", "Campus@123")
    bob = login(client, "bob", "Campus@123")
    admin_headers = auth(admin["access_token"])
    suffix = uuid4().hex[:8]
    route = f"测试路线{suffix}"

    def publish(actor, direction):
        response = client.post("/api/posts", headers=auth(actor["access_token"]), json={
            "section": "carpool",
            "title": f"{route}-{direction}",
            "body": "拼车匹配测试",
            "details": {
                "direction": direction,
                "origin": route,
                "destination": f"终点{suffix}",
                "depart_at": "2027-03-01T08:00:00",
                "seats_total": 2 if direction == "offer" else 1,
                "price_per_person": 10,
                "vehicle": "",
            },
        })
        assert response.status_code == 200, response.text
        post_id = response.json()["data"]["id"]
        reviewed = client.post(
            f"/api/admin/posts/{post_id}/review",
            headers=admin_headers,
            json={"action": "approve", "reason": ""},
        )
        assert reviewed.status_code == 200
        return post_id

    offer_id = publish(alice, "offer")
    seek_id = publish(bob, "seek")

    invited = client.post(
        f"/api/carpool/posts/{offer_id}/invite",
        headers=auth(alice["access_token"]),
        json={"target_post_id": seek_id},
    )
    assert invited.status_code == 200, invited.text
    assert invited.json()["data"]["status"] == "invited"

    notices = client.get(
        "/api/notifications",
        headers=auth(bob["access_token"]),
    ).json()["data"]["items"]
    assert any("拼车匹配邀请" in item["title"] for item in notices)


def test_carpool_contacts_are_encrypted_and_sent_after_approval(client):
    from app.core.database import SessionLocal
    from app.models.carpool import Carpool, CarpoolSignup

    admin = login(client, "admin", "Admin@123")
    alice = login(client, "alice", "Campus@123")
    bob = login(client, "bob", "Campus@123")
    admin_headers = auth(admin["access_token"])
    suffix = uuid4().hex[:8]
    publisher_contact = f"driver_wx_{suffix}"
    applicant_contact = f"rider_wx_{suffix}"

    created = client.post("/api/posts", headers=auth(alice["access_token"]), json={
        "section": "carpool",
        "title": f"联系方式测试拼车{suffix}",
        "body": "确认同行后发送联系方式",
        "details": {
            "direction": "offer",
            "origin": f"起点{suffix}",
            "destination": f"终点{suffix}",
            "depart_at": "2027-04-01T08:00:00",
            "seats_total": 3,
            "price_per_person": 12,
            "vehicle": "",
            "contact": publisher_contact,
        },
    }).json()["data"]
    client.post(
        f"/api/admin/posts/{created['id']}/review",
        headers=admin_headers,
        json={"action": "approve", "reason": ""},
    )

    signup_response = client.post(
        f"/api/carpool/posts/{created['id']}/signup",
        headers=auth(bob["access_token"]),
        json={"seats": 1, "note": "", "contact": applicant_contact},
    )
    assert signup_response.status_code == 200, signup_response.text
    signup_id = signup_response.json()["data"]["id"]

    before = client.get("/api/notifications", headers=auth(bob["access_token"])).json()["data"]
    assert publisher_contact not in str(before)

    db = SessionLocal()
    try:
        carpool = db.query(Carpool).filter(Carpool.post_id == created["id"]).one()
        signup = db.get(CarpoolSignup, signup_id)
        assert carpool.contact_enc and publisher_contact not in carpool.contact_enc
        assert signup.contact_enc and applicant_contact not in signup.contact_enc
    finally:
        db.close()

    approved = client.post(
        f"/api/carpool/signups/{signup_id}/review",
        headers=auth(alice["access_token"]),
        json={"action": "approve"},
    )
    assert approved.status_code == 200, approved.text

    applicant_notices = client.get(
        "/api/notifications",
        headers=auth(bob["access_token"]),
    ).json()["data"]["items"]
    publisher_notices = client.get(
        "/api/notifications",
        headers=auth(alice["access_token"]),
    ).json()["data"]["items"]
    assert all(publisher_contact not in item["body"] for item in applicant_notices)
    assert all(applicant_contact not in item["body"] for item in publisher_notices)

    applicant_contacts = client.get(
        f"/api/carpool/signups/{signup_id}/contacts",
        headers=auth(bob["access_token"]),
    )
    publisher_contacts = client.get(
        f"/api/carpool/signups/{signup_id}/contacts",
        headers=auth(alice["access_token"]),
    )
    assert applicant_contacts.status_code == 200
    assert publisher_contacts.status_code == 200
    assert applicant_contacts.json()["data"]["publisher_contact"] == publisher_contact
    assert publisher_contacts.json()["data"]["applicant_contact"] == applicant_contact

    outsider = login(client, "carol", "Campus@123")
    forbidden = client.get(
        f"/api/carpool/signups/{signup_id}/contacts",
        headers=auth(outsider["access_token"]),
    )
    assert forbidden.status_code == 403

