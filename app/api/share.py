"""Phía học viên, từ lúc mở link tới lúc nhận phản hồi. Mã link đi trong header, không nằm trên URL."""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Form
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import DbSession, Link, Model, SubmittedWork
from app.core.errors import StudyCareError
from app.crud import posts as post_crud
from app.crud import projects as project_crud
from app.models import Insight, Post, PostVersion, Praise, Project, ShareLink
from app.schema.classes import StudentSession
from app.schema.common import FindingView, PraiseView, ShortText
from app.schema.share import (
    CheckedVersion, DemoEntry, DemoStudent, DraftRequest, ImpactAnswer, InsightView, MaskedView, PostView, ProjectView,
    RewriteRequest, ShareLevelView, SharePage, SubmitRequest, ThanksView, ValueAnswer, VersionEdit,
)
from app.services import access, drafting, insights, publishing, reactions
from app.services.policy import EDITABLE, policy_for
from app.services.protection import check_statement, masker_for

router = APIRouter(prefix="/share", tags=["Student"])


def page(db: Session, link: ShareLink) -> SharePage:
    student = db.get(Project, link.project_id).student
    projects = list(project_crud.student_projects(db, student.id))
    ids = [project.id for project in projects]
    found, praises, posts = (project_crud.by_project(db, model, ids) for model in (Insight, Praise, Post))
    post_ids = [post.id for post in posts.values()]
    saves = post_crud.save_counts(db, post_ids)
    received = list(post_crud.reactions(db, post_ids))

    def post_view(post: Post, project: Project) -> PostView:
        # Bản LinkedIn, Facebook chỉ được chép ra ngoài khi công ty (nếu có) đã cho phép.
        released = post.status in ("marketing_review", "published")
        review = post_crud.last_review(db, post.id) if post.status == "changes_requested" else None
        versions = []
        for version in post.versions:
            findings = [FindingView.model_validate(item) for item in publishing.findings_of(db, post, version)]
            versions.append(CheckedVersion(channel=version.channel, title=version.title, body=version.body,
                                           findings=findings))
        return PostView(
            id=post.id, status=post.status, audience=post.audience, purpose=post.purpose, tone=post.tone,
            wish=post.wish, slug=post.slug, confirmed_terms=post.confirmed_terms, versions=versions,
            can_edit=post.status in EDITABLE, can_copy=released, review_note=review.note if review else "",
            saves=saves.get(post.id, 0),
        )

    def project_view(project: Project) -> ProjectView:
        policy, praise, post = policy_for(project.course_class), praises.get(project.id), posts.get(project.id)
        own = [item for item in received if post and item.post_id == post.id]
        insight = found.get(project.id) if project.status == "ready" else None
        masker = masker_for(project, insight)
        masker.mask(project.closing_text)
        return ProjectView(
            id=project.id, title=project.title, course_name=project.course_class.course_name,
            lecturer=project.course_class.lecturer.name, status=insights.status_of(project),
            has_opening=bool(project.opening_text), can_submit=can_submit(project, praise, post),
            policy=ShareLevelView(audience=policy.audience, next_status=policy.next_status, message=policy.message),
            insight=InsightView.model_validate(insight, from_attributes=True) if insight else None,
            praise=PraiseView(text=praise.text, lecturer=praise.lecturer.name) if praise else None,
            masked=[MaskedView(original=item.original, placeholder=item.placeholder)
                    for item in masker.items if item.kind != "student"],
            channels=list(policy.channels),
            post=post_view(post, project) if post and post.versions else None,
            thanks=[ThanksView(sender_name=item.sender_name, message=item.message, created_at=item.created_at,
                               is_new=item.seen_at is None) for item in own if item.kind == "thanks"],
            new_reactions=sum(item.seen_at is None for item in own),
        )

    return SharePage(student_name=student.full_name, student_slug=student.slug, current_project_id=link.project_id,
                     projects=[project_view(project) for project in projects])


def can_submit(project: Project, praise: Praise | None, post: Post | None) -> bool:
    """Nộp lại được cho tới khi giảng viên đã nhận xét hoặc AI đã viết bài dựa trên bản cũ."""
    return project.status != "analyzing" and praise is None and post is None


def own_project(db: Session, link: ShareLink, project_id: int, *, ready: bool = True) -> Project:
    """Link mở được mọi bài của đúng học viên đó, để lần sau tự đăng mà không cần nhắc."""
    student_id = db.get(Project, link.project_id).student_id
    project = db.get(Project, project_id)
    if project is None or project.student_id != student_id or project.deleted_at:
        raise StudyCareError("not_found", "Không tìm thấy bài này.")
    if ready and project.status != "ready":
        raise StudyCareError("conflict", "AI chưa phân tích xong bài này.")
    return project


def own_post(db: Session, link: ShareLink, post_id: int, *, editing: bool = False) -> Post:
    post = post_crud.post(db, post_id, lock=True)
    if post is None:
        raise StudyCareError("not_found", "Không tìm thấy bài này.")
    own_project(db, link, post.project_id)
    if editing and post.status not in EDITABLE:
        raise StudyCareError("conflict", "Bài đang chờ duyệt hoặc đã đăng nên chưa sửa được.")
    return post


def version_of(post: Post, channel: str) -> PostVersion:
    version = next((item for item in post.versions if item.channel == channel), None)
    if version is None:
        raise StudyCareError("not_found", "Bài không có bản này.")
    return version


@router.get("", response_model=SharePage)
def open_page(link: Link, db: DbSession):
    access.touch_link(link)
    db.commit()
    return page(db, link)


@router.get("/demo", response_model=list[DemoStudent])
def demo_students(db: DbSession):
    return access.demo_students(db) if settings.DEMO_MODE else []


@router.post("/demo", response_model=StudentSession)
def enter_as_demo_student(command: DemoEntry, db: DbSession):
    project = db.get(Project, command.project_id) if settings.DEMO_MODE else None
    if project is None or project.deleted_at:
        raise StudyCareError("not_found", "Chế độ trình diễn đang tắt.")
    link = access.ensure_link(db, project)
    db.commit()
    return StudentSession(token=link.token, name=project.student.full_name)


@router.post("/projects/{project_id}/work", response_model=SharePage)
def submit_work(
    project_id: int, link: Link, db: DbSession, tasks: BackgroundTasks, work: SubmittedWork,
    title: Annotated[ShortText, Form()],
):
    """Học viên nộp bài bằng link, file hoặc dán chữ; AI phân tích ngay sau đó."""
    project = own_project(db, link, project_id, ready=False)
    post = project_crud.by_project(db, Post, [project.id]).get(project.id)
    if not can_submit(project, project_crud.praise(db, project.id), post):
        raise StudyCareError("conflict", "Bài đang được phân tích, hoặc đã có nhận xét nên không nộp lại được.")
    if not work.closing:
        raise StudyCareError("invalid_file", "Hãy dán link hoặc chọn file bài cuối khóa.")
    project.title, project.closing_text, project.status = title, work.closing, "waiting"
    project.opening_text = work.opening or project.opening_text
    db.commit()
    return analyze(project_id, link, db, tasks)


@router.post("/projects/{project_id}/analyze", response_model=SharePage)
def analyze(project_id: int, link: Link, db: DbSession, tasks: BackgroundTasks):
    """Trang của học viên gọi khi mở một bài chưa được phân tích."""
    ids = insights.claim(db, [own_project(db, link, project_id, ready=False).id])
    if ids:
        tasks.add_task(insights.analyze_projects, ids)
    return page(db, link)


@router.put("/projects/{project_id}/value", response_model=SharePage)
def answer_value(project_id: int, command: ValueAnswer, link: Link, db: DbSession):
    project_crud.insight(db, own_project(db, link, project_id).id).feels_valuable = command.feels_valuable
    db.commit()
    return page(db, link)


@router.put("/projects/{project_id}/impact", response_model=SharePage)
def answer_impact(project_id: int, command: ImpactAnswer, link: Link, db: DbSession):
    project = own_project(db, link, project_id)
    insight = project_crud.insight(db, project_id)
    text = command.text or insight.impact
    if command.status == "confirmed":
        if not text:
            raise StudyCareError("invalid_request", "Hãy viết một câu về tác động của bài.")
        findings = check_statement(project, text)
        if findings:
            raise StudyCareError("unsafe_content", "Câu này sẽ hiện cùng bài khi đăng, nên cần nói chung hơn.",
                                 findings=findings)
        insight.impact = text
    insight.impact_status = command.status
    db.commit()
    return page(db, link)


@router.post("/projects/{project_id}/post", response_model=SharePage)
def draft(project_id: int, command: DraftRequest, link: Link, db: DbSession, model: Model):
    drafting.draft_posts(db, own_project(db, link, project_id), command, model)
    return page(db, link)


@router.put("/posts/{post_id}/versions/{channel}", response_model=SharePage)
def edit(post_id: int, channel: str, command: VersionEdit, link: Link, db: DbSession):
    post = own_post(db, link, post_id, editing=True)
    version = version_of(post, channel)
    version.title, version.body, post.confirmed_terms = command.title, command.body, command.confirmed_terms
    db.commit()
    return page(db, link)


@router.post("/posts/{post_id}/versions/{channel}/rewrite", response_model=SharePage)
def rewrite(post_id: int, channel: str, command: RewriteRequest, link: Link, db: DbSession, model: Model):
    post = own_post(db, link, post_id, editing=True)
    drafting.rewrite_version(db, post, version_of(post, channel), command.action, command.paragraph, model)
    return page(db, link)


@router.post("/posts/{post_id}/submit", response_model=SharePage)
def submit(post_id: int, command: SubmitRequest, link: Link, db: DbSession):
    publishing.submit(db, own_post(db, link, post_id), command)
    return page(db, link)


@router.post("/posts/{post_id}/withdraw", response_model=SharePage)
def withdraw(post_id: int, link: Link, db: DbSession):
    publishing.withdraw(db, own_post(db, link, post_id))
    return page(db, link)


@router.post("/seen", status_code=204)
def seen(link: Link, db: DbSession):
    student_id = db.get(Project, link.project_id).student_id
    ids = [project.id for project in project_crud.student_projects(db, student_id)]
    reactions.mark_seen(db, [post.id for post in project_crud.by_project(db, Post, ids).values()])
