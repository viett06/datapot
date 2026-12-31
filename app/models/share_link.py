from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class ShareLink(BaseModel):
    """Link riêng của học viên. Ai giữ link thì thao tác được trên bài, nên mã phải khó đoán."""

    __tablename__ = "share_links"

    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), unique=True)
    token: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Trợ giảng đã gửi. Bài đăng khi chưa có lời mời được tính là tự đăng.
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    opened_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
