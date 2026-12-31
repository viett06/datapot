from sqlalchemy import CheckConstraint, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel, one_of
from app.models.course_class import CourseClass
from app.models.student import Student

# empty: học viên đã có trong lớp nhưng chưa nộp bài cuối khóa.
PROJECT_STATUSES = ("empty", "waiting", "analyzing", "ready", "failed")


class Project(BaseModel):
    """Bài đầu khóa và bài cuối khóa của một học viên trong một lớp."""

    __tablename__ = "projects"
    __table_args__ = (
        UniqueConstraint("class_id", "student_id"),
        CheckConstraint(one_of("status", PROJECT_STATUSES), name="valid_status"),
    )

    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    # Chỉ giữ phần chữ trích từ file, không lưu file gốc.
    opening_text: Mapped[str] = mapped_column(Text)
    closing_text: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default="waiting", server_default="waiting")

    course_class: Mapped[CourseClass] = relationship()
    student: Mapped[Student] = relationship()
