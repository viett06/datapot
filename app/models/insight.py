from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel, JsonColumn, one_of

IMPACT_STATUSES = ("suggested", "confirmed", "removed")


class Insight(BaseModel):
    """Giá trị AI tìm thấy trong bài. Tác động chỉ được dùng sau khi học viên xác nhận."""

    __tablename__ = "insights"
    __table_args__ = (CheckConstraint(one_of("impact_status", IMPACT_STATUSES), name="valid_impact_status"),)

    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), unique=True)
    progress_before: Mapped[str] = mapped_column(Text)
    progress_after: Mapped[str] = mapped_column(Text)
    # [{"text": ..., "evidence": ...}]; evidence là đoạn trích nguyên văn từ bài.
    strengths: Mapped[list[dict[str, str]]] = mapped_column(JsonColumn)
    impact: Mapped[str] = mapped_column(Text)
    impact_evidence: Mapped[str] = mapped_column(Text)
    impact_status: Mapped[str] = mapped_column(String(16), default="suggested", server_default="suggested")
    # Cụm từ nhạy cảm AI nhận ra thêm, ngoài các mẫu nhận diện sẵn có.
    sensitive_terms: Mapped[list[str]] = mapped_column(JsonColumn, default=list, server_default="[]")
    # Trả lời của học viên cho câu "Bạn có thấy bài mình có giá trị?" (chỉ số 80%).
    feels_valuable: Mapped[bool | None] = mapped_column(Boolean)
    ai_source: Mapped[str] = mapped_column(String(80))
