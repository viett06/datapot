from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class Student(BaseModel):
    """Học viên không có tài khoản; email giúp nhận ra cùng một người qua nhiều khóa."""

    __tablename__ = "students"

    email: Mapped[str] = mapped_column(String(254), unique=True)
    full_name: Mapped[str] = mapped_column(String(160))
    slug: Mapped[str] = mapped_column(String(80), unique=True)
