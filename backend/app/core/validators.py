"""输入校验与内容风控。"""
import re

from .errors import BizError, ERR_PARAM

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,32}$")

CN_PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
QQ_RE = re.compile(r"(?<!\d)(?:[1-9]\d{4,10})(?!\d)")
WECHAT_RE = re.compile(
    r"(?:微信|weixin|wechat|vx|v信|威信|加我)\s*[:：]?\s*([A-Za-z][-_A-Za-z0-9]{5,19})",
    re.IGNORECASE,
)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
URL_RE = re.compile(r"https?://|www\.", re.IGNORECASE)

CONTACT_HINT_WORDS = ("电话", "手机", "手机号", "微信", "qq", "扣扣", "vx", "加我", "号码", "联系我")
PROHIBITED_GROUPS = {
    "色情低俗": (
        "色情", "淫秽", "裸聊", "约炮", "招嫖", "成人视频", "黄片", "成人网站", "性交易",
    ),
    "暴力血腥": (
        "暴力", "杀人", "砍人", "血腥", "爆炸物", "自制炸弹", "枪支", "弹药", "虐杀", "碎尸",
    ),
    "违法违禁": (
        "毒品", "冰毒", "海洛因", "大麻", "赌博", "博彩", "洗钱", "诈骗",
        "代考", "代写", "刷单", "假证", "办证", "迷药", "管制刀具", "气枪", "违禁品",
    ),
}


def validate_username(username: str) -> None:
    if not USERNAME_RE.match(username or ""):
        raise BizError(ERR_PARAM, "用户名需为 3-32 位的字母、数字或下划线")


def scan_content_risk(text: str) -> dict:
    """扫描联系方式和违法风险词，返回命中明细与风险等级。

    仅做“风控提示/降权”，不阻断正常发布。
    """
    text = text or ""
    lowered = text.lower()
    contact_hits: list[str] = []
    if CN_PHONE_RE.search(text):
        contact_hits.append("phone")
    if EMAIL_RE.search(text):
        contact_hits.append("email")
    if WECHAT_RE.search(text):
        contact_hits.append("wechat")
    if URL_RE.search(text):
        contact_hits.append("url")
    # 无提示词时的裸 QQ 号误报率高，仅在出现联系类提示词时才判定
    if any(w in lowered for w in CONTACT_HINT_WORDS) and QQ_RE.search(text):
        contact_hits.append("qq")

    categories: list[str] = []
    matched_terms: list[str] = []
    if contact_hits:
        categories.append("联系方式")
    for category, words in PROHIBITED_GROUPS.items():
        for word in words:
            if word.lower() in lowered:
                if category not in categories:
                    categories.append(category)
                if word not in matched_terms:
                    matched_terms.append(word)

    prohibited_hit = any(category in PROHIBITED_GROUPS for category in categories)
    if prohibited_hit or len(contact_hits) >= 2 or len(categories) >= 2:
        level = "high"
    elif categories:
        level = "medium"
    else:
        level = "none"
    return {
        "hits": contact_hits + [category for category in categories if category != "联系方式"],
        "contact_hits": contact_hits,
        "categories": categories,
        "terms": matched_terms[:20],
        "count": len(categories),
        "level": level,
        "has_contact": bool(contact_hits),
        "has_prohibited": prohibited_hit,
    }


def scan_contact(text: str) -> dict:
    """兼容旧调用，返回包含内容风险的综合扫描结果。"""
    return scan_content_risk(text)


def mask_contact(value: str) -> str:
    """展示用脱敏。"""
    value = value or ""
    if len(value) <= 4:
        return "*" * len(value)
    return value[:2] + "*" * (len(value) - 4) + value[-2:]
