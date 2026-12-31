from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel, one_of

REACTION_KINDS = ("save", "thanks")


class Reaction(BaseModel):
    """Lượt lưu và lời cảm ơn của người đọc, gửi riêng về cho học viên."""

    __tablename__ = "reactions"
    __table_args__ = (
        UniqueConstraint("post_id", "kind", "visitor_id"),
        CheckConstraint(one_of("kind", REACTION_KINDS), name="valid_kind"),
    )

    post_id: Mapped[int] = mapped_column(ForeignKey("posts.id"))
    kind: Mapped[str] = mapped_column(String(16))
    # UUID do trình duyệt người đọc tự sinh, chỉ để mỗi người tính một lần.
    visitor_id: Mapped[str] = mapped_column(String(36))
    sender_name: Mapped[str] = mapped_column(String(80), default="", server_default="")
    message: Mapped[str] = mapped_column(Text, default="", server_default="")
    seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
