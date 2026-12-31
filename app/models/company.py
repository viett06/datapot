from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel, JsonColumn


class Company(BaseModel):
    """Khách doanh nghiệp. Lớp đại chúng không gắn với công ty nào."""

    __tablename__ = "companies"

    code: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(160))
    # Tên khách hàng, dự án, sản phẩm mà công ty muốn luôn được che.
    sensitive_terms: Mapped[list[str]] = mapped_column(JsonColumn, default=list, server_default="[]")
    # Đồng nghiệp mở trang nội bộ bằng link chứa mã này, không cần tài khoản.
    reader_token: Mapped[str] = mapped_column(String(64), unique=True)
