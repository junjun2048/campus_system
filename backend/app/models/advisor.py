"""导师评价分区：导师档案是一条帖子，扩展表保存学院等信息，评价挂在该帖之下。

与交易、失物、拼车、活动完全一致，导师档案同样使用 posts 主表承载，
因此审核、驳回、下架、举报、检索、统计、通知、浏览、点赞、收藏与留言全部复用。
"""
from sqlalchemy import Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .base import TimestampMixin
from ..core.database import Base

ADVISOR_SECTION = "advisor"
ADVISOR_KIND = "profile"

REVIEW_STATUS = ("pending", "published", "rejected", "removed")

# 评价维度定义，字段名对应中文名，高分表示该项越好
REVIEW_DIMENSIONS = {
    "rating_guidance": "学术指导",
    "rating_relation": "师生关系",
    "rating_support": "补助待遇",
    "rating_career": "推荐就业",
}

REVIEW_TAGS = ("放养", "push", "补助充足", "补助一般", "不卡毕业", "要求严格",
               "尊重学生", "沟通顺畅", "资源丰富", "方向前沿", "事务较多", "推荐就业强")

STAGES = ("本科科研", "硕士", "博士", "博士后", "已毕业", "其他")


class AdvisorProfile(Base, TimestampMixin):
    """帖子的一对一扩展信息，post_id 对应 posts 中 section 为 advisor 的记录。"""
    __tablename__ = "advisor_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"),
                                         unique=True, index=True)
    college: Mapped[str] = mapped_column(String(64), index=True)
    department: Mapped[str] = mapped_column(String(64), default="")
    academic_title: Mapped[str] = mapped_column(String(32), default="")
    research: Mapped[str] = mapped_column(String(255), default="")
    homepage: Mapped[str] = mapped_column(String(255), default="")
    # 评分缓存，由已公开评价实时重算
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    score_guidance: Mapped[float] = mapped_column(Float, default=0.0)
    score_relation: Mapped[float] = mapped_column(Float, default=0.0)
    score_support: Mapped[float] = mapped_column(Float, default=0.0)
    score_career: Mapped[float] = mapped_column(Float, default=0.0)
    score_overall: Mapped[float] = mapped_column(Float, default=0.0, index=True)


class AdvisorReview(Base, TimestampMixin):
    """匿名评价，挂在对应该导师的帖子之下；作者身份仅管理员可追溯。"""
    __tablename__ = "advisor_reviews"
    __table_args__ = (UniqueConstraint("post_id", "author_id", name="uq_advisor_reviewer"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    rating_guidance: Mapped[int] = mapped_column(Integer, default=3)
    rating_relation: Mapped[int] = mapped_column(Integer, default=3)
    rating_support: Mapped[int] = mapped_column(Integer, default=3)
    rating_career: Mapped[int] = mapped_column(Integer, default=3)
    score_overall: Mapped[float] = mapped_column(Float, default=0.0)
    content: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    stage: Mapped[str] = mapped_column(String(16), default="")
    grad_year: Mapped[str] = mapped_column(String(16), default="")
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    reject_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
