from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel, one_of
from app.models.company import Company
from app.models.staff_member import StaffMember

SHARE_LEVELS = ("blocked", "internal", "public_review", "public")


class CourseClass(BaseModel):
    """Một lớp học; lớp doanh nghiệp chưa chọn mức chia sẻ thì chưa đăng được bài nào."""

    __tablename__ = "classes"
    __table_args__ = (
        CheckConstraint(one_of("share_level", SHARE_LEVELS), name="valid_share_level"),
        CheckConstraint("company_id IS NOT NULL OR share_level IS NULL", name="share_level_scope"),
    )

    company_id: Mapped[int | None] = mapped_column(ForeignKey("companies.id"), index=True)
    lecturer_id: Mapped[int] = mapped_column(ForeignKey("staff_members.id"), index=True)
    assistant_id: Mapped[int] = mapped_column(ForeignKey("staff_members.id"), index=True)
    code: Mapped[str] = mapped_column(String(40), unique=True)
    course_name: Mapped[str] = mapped_column(String(160))
    ends_on: Mapped[date]
    share_level: Mapped[str | None] = mapped_column(String(16))

    company: Mapped[Company | None] = relationship()
    lecturer: Mapped[StaffMember] = relationship(foreign_keys=[lecturer_id])
