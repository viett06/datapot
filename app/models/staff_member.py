from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, true
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel, one_of

STAFF_ROLES = ("assistant", "lecturer", "marketing", "company")


class StaffMember(BaseModel):
    """Trợ giảng, giảng viên, Marketing của Datapot và Nhân sự – Đào tạo của công ty."""

    __tablename__ = "staff_members"
    __table_args__ = (
        CheckConstraint(one_of("role", STAFF_ROLES), name="valid_role"),
        CheckConstraint("(role = 'company') = (company_id IS NOT NULL)", name="company_role"),
    )

    company_id: Mapped[int | None] = mapped_column(ForeignKey("companies.id"), index=True)
    name: Mapped[str] = mapped_column(String(160))
    role: Mapped[str] = mapped_column(String(16))
    # Chỉ lưu SHA-256 của mã truy cập; mã gốc hiện một lần lúc tạo.
    code_hash: Mapped[str] = mapped_column(String(64), unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=true())
