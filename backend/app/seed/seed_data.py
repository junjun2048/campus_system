"""生成可演示、可测试的种子数据（覆盖六个分区与密码技术关键路径）。"""
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.security import utcnow_naive
from ..models.user import User
from ..schemas.post import PostCreateIn
from ..schemas.section import MatchProfileIn, SignupIn
from ..services import (
    auth_service, match_service, message_service, post_service, report_service,
    signup_service, social_service, trade_service,
)

DEFAULT_PASSWORD = "Campus@123"


def _mk(db: Session, admin: User, author: User, section: str, title: str, body: str,
        details: dict | None = None, kind: str = "", days_ago: int = 0,
        anonymous: bool = False) -> int:
    created = post_service.create_post(db, author, PostCreateIn(
        section=section, kind=kind, title=title, body=body,
        details=details or {}, is_anonymous=anonymous,
    ))
    post_id = created["id"]
    post_service.review_post(db, admin, post_id, "approve")
    if days_ago:
        post = post_service.get_post_or_404(db, post_id)
        post.created_at = utcnow_naive() - timedelta(days=days_ago)
        db.commit()
    return post_id


def _seed_user(db: Session, username: str, nickname: str, index: int) -> User:
    return auth_service.register(
        db, username, DEFAULT_PASSWORD, nickname,
        email=f"{username}@campus-wall.local",
        phone=f"1380000{index:04d}",
    )


def seed(db: Session) -> dict:
    if db.scalar(select(User).limit(1)) is not None:
        return {"skipped": True, "reason": "数据库已有数据"}

    # ---------------- 用户 ----------------
    admin = auth_service.register(
        db, "admin", "Admin@123", "平台管理员",
        email="admin@campus-wall.local", phone="13800000001",
    )
    admin.role = "admin"
    db.commit()

    alice = _seed_user(db, "alice", "爱丽丝", 2)
    bob = _seed_user(db, "bob", "小博", 3)
    carol = _seed_user(db, "carol", "卡罗尔", 4)
    dave = _seed_user(db, "dave", "大卫", 5)
    erin = _seed_user(db, "erin", "艾琳", 6)

    # 额外的匹配演示用户：用于演示「推荐新的人 / 换一批」
    ming = _seed_user(db, "ming", "小林", 7)
    tao = _seed_user(db, "tao", "小陶", 8)
    hao = _seed_user(db, "hao", "小浩", 9)
    kai = _seed_user(db, "kai", "小凯", 10)
    long = _seed_user(db, "long", "小龙", 11)
    jing = _seed_user(db, "jing", "小静", 12)
    xin = _seed_user(db, "xin", "小欣", 13)
    yuqi = _seed_user(db, "yuqi", "小雨", 14)

    seeded_users = [
        admin, alice, bob, carol, dave, erin,
        ming, tao, hao, kai, long, jing, xin, yuqi,
    ]
    now = utcnow_naive()

    # ---------------- 分区一：闲置交易 ----------------
    p_bike = _mk(db, admin, alice, "trade", "九成新山地自行车转让",
                 "毕业离校，九成新山地车，可试骑，校内自提，不议价。",
                 {"trade_type": "sell", "price": 150.0, "condition": "九成新",
                  "location": "三号宿舍楼下", "deadline": (now + timedelta(days=7)).isoformat()},
                 days_ago=3)
    _mk(db, admin, bob, "trade", "求购考研英语真题（近三年）",
        "求购近三年考研英语真题，价格好商量，校内面交。",
        {"trade_type": "buy", "price": 30.0, "condition": "有笔记更好",
         "location": "图书馆门口"}, days_ago=5)
    _mk(db, admin, carol, "trade", "交换：高等数学教材换线性代数教材",
        "高数（同济版）八成新，想换一本线性代数教材，同校区交换。",
        {"trade_type": "exchange", "condition": "八成新", "location": "二教一楼"}, days_ago=8)
    p_tent = _mk(db, admin, dave, "trade", "借用：露营帐篷借用一天",
                 "周末露营想借一个双人帐篷，用一天即还，可押学生证。",
                 {"trade_type": "borrow", "condition": "完好",
                  "location": "北门快递点", "deadline": (now + timedelta(days=10)).isoformat()},
                 days_ago=1)

    # ---------------- 分区二：失物招领 ----------------
    _mk(db, admin, alice, "lost", "丢失一张校园卡（姓名：爱丽丝）",
        "昨晚在图书馆三楼自习时丢失校园卡，捡到请联系我，谢谢！",
        {"lost_type": "lost", "item_name": "校园卡", "place": "图书馆三楼",
         "happened_at": (now - timedelta(days=1)).isoformat(), "keep_days": 30},
        days_ago=2)
    _mk(db, admin, bob, "lost", "捡到一把黑色雨伞",
        "在二教 305 教室捡到一把黑色长柄雨伞，失主请描述特征认领。",
        {"lost_type": "found", "item_name": "黑色长柄雨伞", "place": "二教 305",
         "happened_at": now.isoformat(), "keep_days": 30}, days_ago=1)

    # ---------------- 分区三：拼车 ----------------
    p_carpool = _mk(db, admin, alice, "carpool", "周六早 8 点 校门口拼车去火车站",
                    "周六早上 8 点从校门口出发去高铁站，已约车，还余 3 座，人均 25 元。",
                    {"direction": "offer", "origin": "校门口", "destination": "高铁站",
                     "depart_at": (now + timedelta(days=2)).isoformat(),
                     "seats_total": 3, "price_per_person": 25.0, "vehicle": "滴滴快车"},
                    days_ago=1)
    _mk(db, admin, carol, "carpool", "求拼：周日去机场",
        "周日中午的航班，想找人一起拼车去机场分摊费用。",
        {"direction": "seek", "origin": "学校", "destination": "机场",
         "depart_at": (now + timedelta(days=3)).isoformat(),
         "seats_total": 1, "price_per_person": 40.0}, days_ago=1)

    # ---------------- 分区四：校园活动 ----------------
    p_activity = _mk(db, admin, dave, "activity", "街舞社秋季招新",
                     "街舞社开始招新啦！零基础也可以来，每周两次训练，欢迎加入。",
                     {"activity_type": "recruit", "organizer": "街舞社", "place": "体育馆 2 楼",
                      "start_at": (now + timedelta(days=5)).isoformat(),
                      "signup_deadline": (now + timedelta(days=4)).isoformat(), "quota": 30},
                     days_ago=2)
    _mk(db, admin, erin, "activity", "周末志愿服务报名（敬老院）",
        "本周日前往敬老院做志愿服务，可计入志愿时长，限 20 人。",
        {"activity_type": "promotion", "organizer": "青年志愿者协会", "place": "校外敬老院",
         "start_at": (now + timedelta(days=6)).isoformat(),
         "signup_deadline": (now + timedelta(days=5)).isoformat(), "quota": 20}, days_ago=1)
    _mk(db, admin, bob, "activity", "组队：数学建模竞赛找队友",
        "准备参加校赛，已有两人，还差一名擅长编程的同学，一起组队。",
        {"activity_type": "team", "organizer": "个人", "quota": 3}, days_ago=4)

    # ---------------- 分区五：校园杂谈 ----------------
    p_gossip = _mk(db, admin, bob, "gossip", "今天食堂新窗口的麻辣香锅真不错",
                   "新开的那个窗口，麻辣香锅分量足还便宜，推荐大家去试试。",
                   kind="share", days_ago=1)
    _mk(db, admin, carol, "gossip", "表白树洞：致图书馆三楼靠窗位置的你",
        "每次自习都能看到你，白色卫衣，喜欢在窗边看书。希望你也能看到这条。",
        kind="confession", days_ago=1, anonymous=True)
    _mk(db, admin, dave, "gossip", "吐槽：为什么教务系统又崩了",
        "选课高峰期教务系统又卡住了，大家有同样的情况吗？",
        kind="complaint", days_ago=2)

    # ---------------- 分区六：恋爱匹配 ----------------
    _mk(db, admin, alice, "match", "征友：喜欢摄影和跑步的女生",
        "平时喜欢摄影、跑步、看展，希望遇到聊得来的人。",
        kind="seeker", days_ago=2)
    match_service.upsert_profile(db, alice, MatchProfileIn(
        gender="female", grade="大三", expect_gender="male",
        interests=["摄影", "跑步", "旅行"], intro="爱笑爱运动，喜欢用镜头记录生活。",
        contact="alice_wechat_001"))
    match_service.upsert_profile(db, dave, MatchProfileIn(
        gender="male", grade="大三", expect_gender="female",
        interests=["摄影", "音乐", "跑步"], intro="沉稳内敛，喜欢摄影和吉他。",
        contact="dave_wechat_002"))
    match_service.upsert_profile(db, bob, MatchProfileIn(
        gender="male", grade="大四", expect_gender="female",
        interests=["编程", "篮球"], intro="程序猿一枚，球场上见。",
        contact="bob_wechat_003"))

    for user, gender, grade, expect, interests, intro, contact in [
        (ming, "male", "大三", "female", ["摄影", "篮球"], "爱运动，周末基本都在球场。", "ming_wx_101"),
        (tao, "male", "大四", "female", ["音乐", "旅行"], "喜欢民谣，也想找个人一起长途旅行。", "tao_wx_102"),
        (hao, "male", "大二", "female", ["编程", "游戏"], "白天写代码，晚上打游戏。", "hao_wx_103"),
        (kai, "male", "大三", "female", ["美食", "跑步"], "会做几道拿手菜，也坚持夜跑。", "kai_wx_104"),
        (long, "male", "大四", "female", ["摄影", "读书"], "安静一点，喜欢拍照和看书。", "long_wx_105"),
        (jing, "female", "大三", "male", ["读书", "绘画"], "喜欢画画，也常去看展。", "jing_wx_106"),
        (xin, "female", "大二", "male", ["音乐", "美食"], "爱吃爱唱歌，性格外向。", "xin_wx_107"),
        (yuqi, "female", "大四", "male", ["旅行", "摄影"], "想去很多地方，用相机记录。", "yuqi_wx_108"),
    ]:
        match_service.upsert_profile(db, user, MatchProfileIn(
            gender=gender, grade=grade, expect_gender=expect,
            interests=interests, intro=intro, contact=contact))

    # ---------------- 互动：留言 / 点赞 / 收藏 ----------------
    social_service.add_comment(db, bob, p_bike, "请问能便宜点吗？")
    social_service.add_comment(db, carol, p_bike, "车况看着不错，周末有空看看。")
    social_service.add_comment(db, erin, p_activity, "零基础真的可以吗？想报名！")
    social_service.add_comment(db, alice, p_gossip, "改天去尝尝！", is_anonymous=True)
    for post_id in (p_bike, p_carpool, p_activity, p_gossip):
        social_service.toggle_reaction(db, alice, post_id, "like")
        social_service.toggle_reaction(db, bob, post_id, "like")
        social_service.toggle_reaction(db, carol, post_id, "favorite")
    post_service.view_post(db, p_bike, bob)
    post_service.view_post(db, p_bike, carol)
    post_service.view_post(db, p_gossip, dave)

    # ---------------- 交易流程：预定 → 同意 → 交接 ----------------
    deal = trade_service.reserve(db, bob, p_bike, "周六下午方便交接")
    agreed = trade_service.agree(db, alice, deal.id)
    bike_code = agreed["code"]
    trade_service.complete(db, alice, deal.id, bike_code)     # 一笔已完成

    deal2 = trade_service.reserve(db, erin, p_tent, "周日用一天，谢谢")
    agreed2 = trade_service.agree(db, dave, deal2.id)          # 一笔待交接

    # ---------------- 报名：拼车 / 活动 ----------------
    signup = signup_service.carpool_signup(db, erin, p_carpool, seats=1, note="带一个行李箱")
    signup_service.carpool_review(db, alice, signup.id, "approve")
    asg = signup_service.activity_signup(db, alice, p_activity, note="零基础想学")
    signup_service.activity_review(db, dave, asg.id, "approve")

    # ---------------- 匹配：双向同意 ----------------
    pair = match_service.create_or_get_pair(db, alice, dave.id)
    match_service.pair_action(db, alice, pair.id, "agree")
    match_service.pair_action(db, dave, pair.id, "agree")

    # ---------------- 站内消息（AES-GCM 加密） ----------------
    message_service.send_message(db, alice, bob.id, "你好，自行车还在的，方便约个时间吗？")
    message_service.send_message(db, bob, alice.id, "好的，周六下午三点在宿舍楼下见。")

    # ---------------- 举报 ----------------
    report_service.create_report(db, erin, "post", p_gossip, "疑似包含站外引流内容")

    # ---------------- 分区七：导师评价 ----------------
    from ..schemas.advisor import AdvisorCreateIn, AdvisorReviewIn
    from ..services import advisor_service

    students = [alice, bob, carol, dave, erin, ming, tao, hao]
    mentors = [
        ("张伟", "计算机学院", "计算机系", "教授", "机器学习、计算机视觉",
         "放养与指导并重，组会每周一次。"),
        ("李娜", "计算机学院", "软件工程系", "副教授", "程序分析、软件测试",
         "要求严格，但会亲自改论文。"),
        ("王强", "软件学院", "系统结构系", "教授", "分布式系统、云原生",
         "项目资源多，横向课题较多。"),
        ("陈静", "电子信息学院", "信号与信息处理系", "副教授", "阵列信号处理、雷达",
         "对学生的毕业进度比较关心。"),
        ("刘洋", "数学学院", "概率统计系", "教授", "随机分析、金融数学",
         "偏理论，适合想读博的同学。"),
        ("赵敏", "外国语学院", "英语系", "讲师", "二语习得、翻译研究",
         "氛围轻松，鼓励参加学术会议。"),
    ]
    advisors = []
    for name, college, dept, title, research, note in mentors:
        post, profile = advisor_service.create_advisor(db, students[0], AdvisorCreateIn(
            name=name, college=college, department=dept, title=title,
            research=research, homepage=""))
        advisor_service.review_advisor(db, admin, post.id, "approve", "演示数据：信息完整")
        advisors.append(post)

    sample_reviews = [
        (0, 1, (5, 5, 4, 4), "组会不占用太多时间，论文修改很细致，方向也比较前沿。",
         ["尊重学生", "方向前沿"], "硕士", "2023"),
        (0, 2, (4, 5, 4, 3), "老师人很好，遇到问题随时可以约时间讨论。",
         ["沟通顺畅", "尊重学生"], "博士", "2022"),
        (0, 3, (5, 4, 3, 4), "资源不错，算力比较充足；补助中等。",
         ["资源丰富"], "硕士", "2024"),
        (1, 4, (5, 3, 4, 5), "要求确实严格，但毕业都有不错的去向，就业推荐很给力。",
         ["push", "推荐就业强"], "硕士", "2022"),
        (1, 5, (4, 4, 4, 4), "整体比较平衡，适合想踏实做研究的同学。",
         ["要求严格"], "博士", "2023"),
        (2, 6, (3, 3, 5, 4), "横向项目比较多，能学到工程能力；补助是同学里偏高的。",
         ["补助充足", "事务较多"], "硕士", "2023"),
        (2, 7, (3, 4, 5, 3), "事情是多了点，但补助到位，毕业也没有卡人。",
         ["补助充足", "不卡毕业"], "硕士", "2024"),
        (3, 1, (4, 5, 3, 3), "老师很关心学生生活，毕业进度会主动帮你规划。",
         ["尊重学生", "不卡毕业"], "硕士", "2023"),
        (3, 2, (4, 4, 4, 4), "方向偏工程，找工作不算难。",
         ["沟通顺畅"], "已毕业", "2021"),
        (4, 3, (5, 4, 3, 3), "理论功底很强，想读博的可以优先考虑。",
         ["方向前沿"], "博士", "2022"),
        (5, 4, (4, 5, 3, 3), "氛围轻松，人也非常nice，会议机会不少。",
         ["尊重学生", "资源丰富"], "硕士", "2024"),
        (5, 5, (5, 5, 4, 3), "老师会认真改每一稿，交流很顺畅。",
         ["沟通顺畅", "尊重学生"], "本科科研", "2025"),
    ]
    for idx, sidx, ratings, content, tags, stage, year in sample_reviews:
        review = advisor_service.submit_review(db, students[sidx], advisors[idx].id, AdvisorReviewIn(
            rating_guidance=ratings[0], rating_relation=ratings[1],
            rating_support=ratings[2], rating_career=ratings[3],
            content=content, tags=tags, stage=stage, grad_year=year))
        advisor_service.review_review(db, admin, review.id, "approve")

    # 留两条待审核评价与一位待审核导师，便于管理员审核演示
    advisor_service.submit_review(db, students[6], advisors[0].id, AdvisorReviewIn(
        rating_guidance=2, rating_relation=3, rating_support=2, rating_career=3,
        content="（待审核示例）方向比较自由，但需要自己推动进度。",
        tags=["放养"], stage="硕士", grad_year="2024"))
    advisor_service.submit_review(db, students[1], advisors[2].id, AdvisorReviewIn(
        rating_guidance=4, rating_relation=4, rating_support=4, rating_career=4,
        content="（待审核示例）项目多，能锻炼人。",
        tags=["事务较多"], stage="硕士", grad_year="2025"))
    advisor_service.create_advisor(db, students[1], AdvisorCreateIn(
        name="孙浩", college="物理学院", department="应用物理系", title="副教授",
        research="凝聚态物理、材料计算", homepage=""))

    return {
        "skipped": False,
        "admin": "admin / Admin@123",
        "students": ["alice", "bob", "carol", "dave", "erin"],
        "match_demo_users": ["ming", "tao", "hao", "kai", "long", "jing", "xin", "yuqi"],
        "advisor_seed": {"advisors": len(advisors), "published_reviews": len(sample_reviews),
                         "pending_reviews": 2, "pending_advisors": 1},
        "student_password": DEFAULT_PASSWORD,
        "demo_handoff_code": agreed2["code"],
        "demo_handoff_ticket": agreed2["ticket"][:16] + "...",
    }
