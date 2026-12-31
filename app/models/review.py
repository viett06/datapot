from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel, one_of

DECISIONS = ("approved", "changes_requested", "taken_down")
REASONS = ("data_leak", "quality", "company_policy")


class Review(BaseModel):
    """Nhật ký duyệt và gỡ bài. Chỉ thêm dòng mới, không sửa dòng cũ."""

    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint(one_of("decision", DECISIONS), name="valid_decision"),
        CheckConstraint(one_of("reason", REASONS), name="valid_reason"),
    )

    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id"), index=True)
    staff_id: Mapped[int] = mapped_column(ForeignKey("staff_members.id"), index=True)
    decision: Mapped[str] = mapped_column(String(24))
    reason: Mapped[str | None] = mapped_column(String(24))
    note: Mapped[str] = mapped_column(Text, default="", server_default="")
