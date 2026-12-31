"""Đọc bài chia sẻ, phản hồi của người đọc và hàng chờ duyệt."""

from collections.abc import Collection

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import CourseClass, Post, Project, Reaction, Review, Student

POST_LOADS = (
    selectinload(Post.versions),
    joinedload(Post.project).joinedload(Project.student),
    joinedload(Post.project).joinedload(Project.course_class).joinedload(CourseClass.company),
    joinedload(Post.project).joinedload(Project.course_class).joinedload(CourseClass.lecturer),
)


def post(db: Session, post_id: int, *, lock: bool = False) -> Post | None:
    query = select(Post).options(*POST_LOADS).where(Post.id == post_id)
    return db.scalar(query.with_for_update(of=Post) if lock else query)


def _visible(audience: str, company_id: int | None):
    """Bài đang hiện cho người đọc: công khai, hoặc nội bộ của đúng một công ty."""
    query = (
        select(Post).options(*POST_LOADS).join(Post.project).join(Project.course_class)
        .where(Post.status == "published", Post.audience == audience, Project.deleted_at.is_(None),
               CourseClass.deleted_at.is_(None))
    )
    return query.where(CourseClass.company_id == company_id) if audience == "internal" else query


def published(db: Session, audience: str = "public", company_id: int | None = None):
    return db.scalars(_visible(audience, company_id).order_by(Post.published_at.desc()))


def published_by_slug(db: Session, slug: str, audience: str, company_id: int | None = None) -> Post | None:
    return db.scalar(_visible(audience, company_id).where(Post.slug == slug))


def published_by_student(db: Session, student_slug: str):
    query = _visible("public", None).join(Project.student).where(Student.slug == student_slug)
    return db.scalars(query.order_by(Post.published_at.desc()))


def with_status(db: Session, statuses: Collection[str], company_id: int | None = None):
    query = (
        select(Post).options(*POST_LOADS).join(Post.project).join(Project.course_class)
        .where(Post.status.in_(statuses), Project.deleted_at.is_(None), CourseClass.deleted_at.is_(None))
    )
    if company_id is not None:
        query = query.where(CourseClass.company_id == company_id)
    return db.scalars(query.order_by(Post.consented_at))


def active_in_class(db: Session, class_id: int):
    """Bài đang chờ duyệt hoặc đã đăng của một lớp."""
    return db.scalars(select(Post).join(Post.project).where(
        Project.class_id == class_id, Post.status.in_(("company_review", "marketing_review", "published"))))


def save_counts(db: Session, post_ids: Collection[int]) -> dict[int, int]:
    rows = db.execute(select(Reaction.post_id, func.count()).where(
        Reaction.post_id.in_(post_ids), Reaction.kind == "save", Reaction.deleted_at.is_(None),
    ).group_by(Reaction.post_id))
    return {post_id: count for post_id, count in rows}


def reactions(db: Session, post_ids: Collection[int]):
    return db.scalars(select(Reaction).where(Reaction.post_id.in_(post_ids)).order_by(Reaction.id.desc()))


def last_review(db: Session, post_id: int) -> Review | None:
    return db.scalar(select(Review).where(Review.post_id == post_id).order_by(Review.id.desc()).limit(1))
