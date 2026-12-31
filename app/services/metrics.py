"""Năm chỉ số ở mục Benchmark của đề xuất, tính từ dữ liệu thật trong hệ thống."""

from statistics import median

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Insight, Post, Project, Review
from app.schema.stories import Metric


def benchmark(db: Session) -> list[Metric]:
    answers = list(db.scalars(select(Insight.feels_valuable).where(Insight.feels_valuable.is_not(None))))
    # Tính trên cả lớp: AI chỉ phân tích khi học viên mở link, nên không lấy riêng những người đã mở.
    students = db.scalar(select(func.count(Project.student_id.distinct())).where(Project.deleted_at.is_(None)))
    published = db.execute(select(Post.origin, Post.active_seconds, Project.student_id)
        .join(Project, Project.id == Post.project_id)
        .where(Post.status == "published", Post.deleted_at.is_(None), Project.deleted_at.is_(None))).all()
    seconds = [row.active_seconds for row in published if row.active_seconds is not None]
    leaks = db.scalar(select(func.count(Review.post_id.distinct()))
        .where(Review.decision == "taken_down", Review.reason == "data_leak"))
    return [
        Metric(key="feels_valuable", value=_percent(sum(answers), len(answers)), target=80, sample=len(answers)),
        Metric(key="students_sharing", value=_percent(len({row.student_id for row in published}), students),
               target=30, sample=students),
        Metric(key="self_posted", value=_percent(sum(row.origin == "self" for row in published), len(published)),
               target=50, sample=len(published)),
        Metric(key="minutes_spent", value=round(median(seconds) / 60, 1) if seconds else None,
               target=2, sample=len(seconds)),
        Metric(key="data_leaks", value=leaks, target=0, sample=len(published)),
    ]


def _percent(part: int, whole: int) -> float | None:
    return round(100 * part / whole, 1) if whole else None
