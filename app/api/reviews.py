"""Bước 6: Marketing duyệt bài lên web, công ty duyệt bài của lớp mình."""

from fastapi import APIRouter

from app.core.dependencies import Datapot, DbSession, Reviewer
from app.core.errors import StudyCareError
from app.crud import posts as post_crud
from app.crud import projects as project_crud
from app.models import Insight, Post, Praise
from app.schema.common import FindingView, PraiseView, VersionView
from app.schema.reviews import ReviewDecision, ReviewItem, ReviewQueue
from app.schema.stories import Metrics
from app.services import publishing
from app.services.metrics import benchmark

router = APIRouter(tags=["Reviews"])


@router.get("/reviews", response_model=ReviewQueue)
def queue(staff: Reviewer, db: DbSession):
    waiting = "company_review" if staff.role == "company" else "marketing_review"
    posts = list(post_crud.with_status(db, (waiting, "published"), staff.company_id))
    if staff.role == "marketing":
        posts = [post for post in posts if post.audience == "public"]
    ids = [post.project_id for post in posts]
    insights, praises = (project_crud.by_project(db, model, ids) for model in (Insight, Praise))

    def view(post: Post) -> ReviewItem:
        version, course_class = publishing.primary_version(post), post.project.course_class
        insight, praise = insights[post.project_id], praises.get(post.project_id)
        return ReviewItem(
            id=post.id, status=post.status, slug=post.slug, submitted_at=post.consented_at,
            student_name=post.project.student.full_name, course_name=course_class.course_name,
            company_name=course_class.company.name if course_class.company else None,
            version=VersionView.model_validate(version, from_attributes=True),
            praise=PraiseView(text=praise.text, lecturer=praise.lecturer.name) if praise else None,
            impact=insight.impact if insight.impact_status == "confirmed" else "",
            findings=[FindingView.model_validate(item) for item in publishing.findings_of(db, post, version)],
            confirmed_terms=post.confirmed_terms,
        )

    items = [view(post) for post in posts]
    return ReviewQueue(
        waiting=[item for item in items if item.status == waiting],
        published=[item for item in items if item.status == "published"],
    )


@router.post("/reviews/{post_id}", status_code=204)
def decide(post_id: int, command: ReviewDecision, staff: Reviewer, db: DbSession):
    post = post_crud.post(db, post_id, lock=True)
    if post is None:
        raise StudyCareError("not_found", "Không tìm thấy bài này.")
    publishing.review(db, staff, post, command)


@router.get("/metrics", response_model=Metrics)
def metrics(_staff: Datapot, db: DbSession):
    return Metrics(metrics=benchmark(db))
