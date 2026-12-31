from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel
from app.models.staff_member import StaffMember


class Praise(BaseModel):
    """Câu nhận xét giảng viên đã ký cho một bài."""

    __tablename__ = "praises"

    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), unique=True)
    lecturer_id: Mapped[int] = mapped_column(ForeignKey("staff_members.id"), index=True)
    text: Mapped[str] = mapped_column(Text)
    signed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    lecturer: Mapped[StaffMember] = relationship()
