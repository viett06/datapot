"""Bước 7: trang Câu chuyện học viên trên web, trang nội bộ công ty và phản hồi của người đọc."""

from collections.abc import Iterable
from typing import Annotated

from fastapi import APIRouter, Header
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import DbSession
from app.core.errors import StudyCareError
from app.crud import posts as post_crud
from app.crud import projects as project_crud
from app.models import Company, Insight, Post, Praise, Student
from app.schema.common import PraiseView
from app.schema.stories import Profile, SaveCount, Story, StoryCard, StoryList, ThanksRequest, Visitor
from app.services import reactions
from app.services.publishing import primary_version

router = APIRouter(tags=["Stories"])
ReaderToken = Annotated[str, Header(alias="X-Reader-Token")]


def reader_company(db: Session, token: str) -> Company | None:
    """Không có mã: người đọc web. Có mã: đồng nghiệp trong đúng một công ty."""
    if not token:
        return None
    company = db.scalar(select(Company).where(Company.reader_token == token))
    if company is None:
        raise StudyCareError("unauthorized", "Link nội bộ không đúng hoặc đã được thay.")
    return company


def published_post(db: Session, slug: str, token: str) -> Post:
    company = reader_company(db, token)
    post = post_crud.published_by_slug(
        db, slug, "internal" if company else "public", company.id if company else None)
    if post is None:
        raise StudyCareError("not_found", "Bài này không còn hiển thị.")
    return post


def _card(post: Post, insight: Insight, saves: int) -> dict[str, object]:
    version, project = primary_version(post), post.project
    first = version.body.split("\n\n")[0]
    return {
        "slug": post.slug, "title": version.title, "excerpt": first if len(first) <= 180 else first[:177] + "…",
        "student_name": project.student.full_name, "student_slug": project.student.slug,
        "course_name": project.course_class.course_name, "published_at": post.published_at, "saves": saves,
        "progress_before": insight.progress_before, "progress_after": insight.progress_after,
        "impact": insight.impact if insight.impact_status == "confirmed" else "",
    }


def cards(db: Session, posts: Iterable[Post]) -> list[StoryCard]:
    posts = list(posts)
    insights = project_crud.by_project(db, Insight, [post.project_id for post in posts])
    saves = post_crud.save_counts(db, [post.id for post in posts])
    return [StoryCard(**_card(post, insights[post.project_id], saves.get(post.id, 0))) for post in posts]


@router.get("/stories", response_model=StoryList)
def list_stories(db: DbSession, reader_token: ReaderToken = ""):
    company = reader_company(db, reader_token)
    posts = post_crud.published(db, "internal", company.id) if company else post_crud.published(db)
    return StoryList(company_name=company.name if company else None, stories=cards(db, posts))


@router.get("/stories/{slug}", response_model=Story)
def read_story(slug: str, db: DbSession, reader_token: ReaderToken = ""):
    post = published_post(db, slug, reader_token)
    insight, praise = project_crud.insight(db, post.project_id), project_crud.praise(db, post.project_id)
    return Story(
        **_card(post, insight, post_crud.save_counts(db, [post.id]).get(post.id, 0)),
        body=primary_version(post).body,
        praise=PraiseView(text=praise.text, lecturer=praise.lecturer.name) if praise else None,
    )


@router.put("/stories/{slug}/save", response_model=SaveCount)
def save(slug: str, command: Visitor, db: DbSession, reader_token: ReaderToken = ""):
    post = published_post(db, slug, reader_token)
    return SaveCount(saves=reactions.set_saved(db, post, str(command.visitor_id), True))


@router.post("/stories/{slug}/unsave", response_model=SaveCount)
def unsave(slug: str, command: Visitor, db: DbSession, reader_token: ReaderToken = ""):
    post = published_post(db, slug, reader_token)
    return SaveCount(saves=reactions.set_saved(db, post, str(command.visitor_id), False))


@router.post("/stories/{slug}/thanks", status_code=204)
def thank(slug: str, command: ThanksRequest, db: DbSession, reader_token: ReaderToken = ""):
    post = published_post(db, slug, reader_token)
    reactions.thank(db, post, str(command.visitor_id), command.sender_name, command.message)


@router.get("/profiles/{slug}", response_model=Profile)
def profile(slug: str, db: DbSession):
    """Hồ sơ năng lực công khai: chỉ gồm những bài học viên đã đồng ý đăng lên web."""
    posts = list(post_crud.published_by_student(db, slug))
    if not posts:
        raise StudyCareError("not_found", "Hồ sơ này chưa có bài công khai.")
    student = db.scalar(select(Student).where(Student.slug == slug))
    praises = project_crud.by_project(db, Praise, [post.project_id for post in posts])
    return Profile(name=student.full_name, stories=cards(db, posts), praises=[
        PraiseView(text=item.text, lecturer=item.lecturer.name) for item in praises.values()])
