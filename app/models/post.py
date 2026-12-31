from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel, JsonColumn, one_of
from app.models.project import Project

POST_STATUSES = (
    "draft", "company_review", "marketing_review", "changes_requested", "published", "withdrawn",
)
AUDIENCES = ("public", "internal")
ORIGINS = ("invited", "self")


class Post(BaseModel):
    """Bài chia sẻ của học viên; mỗi bài nộp có một bài chia sẻ, soạn lại thì thay nội dung."""

    __tablename__ = "posts"
    __table_args__ = (
        CheckConstraint(one_of("status", POST_STATUSES), name="valid_status"),
        CheckConstraint(one_of("audience", AUDIENCES), name="valid_audience"),
        CheckConstraint(one_of("origin", ORIGINS), name="valid_origin"),
        CheckConstraint("status <> 'published' OR consented_at IS NOT NULL", name="published_with_consent"),
        Index(None, "status", "audience"),
    )

    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), unique=True)
    # Đặt từ tiêu đề đã qua kiểm tra lúc gửi duyệt; tên bài gốc có thể chứa tên công ty.
    slug: Mapped[str | None] = mapped_column(String(120), unique=True)
    audience: Mapped[str] = mapped_column(String(16))
    origin: Mapped[str] = mapped_column(String(16))
    status: Mapped[str] = mapped_column(String(24), default="draft", server_default="draft")
    purpose: Mapped[str] = mapped_column(String(24))
    tone: Mapped[str] = mapped_column(String(24))
    wish: Mapped[str] = mapped_column(Text, default="", server_default="")
    # Con số hoặc cụm từ bị cảnh báo mà học viên xác nhận được phép giữ.
    confirmed_terms: Mapped[list[str]] = mapped_column(JsonColumn, default=list, server_default="[]")
    # Số lần gọi AI cho bài này, để giới hạn chi phí.
    ai_calls: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    active_seconds: Mapped[int | None] = mapped_column(Integer)
    consented_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    project: Mapped[Project] = relationship()
    versions: Mapped[list["PostVersion"]] = relationship(order_by="PostVersion.id")


class PostVersion(BaseModel):
    """Một bản viết theo nơi đăng."""

    __tablename__ = "post_versions"
    __table_args__ = (UniqueConstraint("post_id", "channel"),)

    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id"))
    channel: Mapped[str] = mapped_column(String(16))
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
