"""Đọc lớp, bài nộp và những thứ gắn với từng bài."""

from collections.abc import Collection

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import CourseClass, Insight, Post, Praise, Project, ShareLink, StaffMember

PROJECT_LOADS = (
    joinedload(Project.student),
    joinedload(Project.course_class).joinedload(CourseClass.company),
    joinedload(Project.course_class).joinedload(CourseClass.lecturer),
)


def classes_of(db: Session, staff: StaffMember):
    owner = CourseClass.lecturer_id if staff.role == "lecturer" else CourseClass.assistant_id
    query = select(CourseClass).options(joinedload(CourseClass.company), joinedload(CourseClass.lecturer))
    return db.scalars(query.where(owner == staff.id).order_by(CourseClass.ends_on.desc(), CourseClass.id))


def company_classes(db: Session, company_id: int):
    return db.scalars(select(CourseClass).where(CourseClass.company_id == company_id)
        .order_by(CourseClass.ends_on.desc(), CourseClass.id))


def class_projects(db: Session, class_id: int):
    return db.scalars(select(Project).options(*PROJECT_LOADS)
        .where(Project.class_id == class_id).order_by(Project.id))


def student_projects(db: Session, student_id: int):
    return db.scalars(select(Project).options(*PROJECT_LOADS)
        .where(Project.student_id == student_id).order_by(Project.id.desc()))


def insight(db: Session, project_id: int) -> Insight | None:
    return db.scalar(select(Insight).where(Insight.project_id == project_id))


def praise(db: Session, project_id: int) -> Praise | None:
    return db.scalar(select(Praise).where(Praise.project_id == project_id))


def link(db: Session, project_id: int) -> ShareLink | None:
    return db.scalar(select(ShareLink).where(ShareLink.project_id == project_id))


def link_by_token(db: Session, token: str) -> ShareLink | None:
    return db.scalar(select(ShareLink).where(ShareLink.token == token))


def by_project(db: Session, model: type, project_ids: Collection[int]) -> dict[int, object]:
    """Bản ghi một–một của mỗi bài (insight, praise, link, post), tra theo project_id."""
    query = select(model).where(model.project_id.in_(project_ids))
    if model is Post:
        query = query.options(selectinload(Post.versions))
    elif model is Praise:
        query = query.options(joinedload(Praise.lecturer))
    return {record.project_id: record for record in db.scalars(query)}
