"""Phía lớp học: thêm học viên, gửi link (bước 2) và giảng viên ký nhận xét (bước 4)."""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Form
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.dependencies import Assistant, DbSession, Lecturer, SubmittedWork, Teacher
from app.core.errors import StudyCareError
from app.crud import posts as post_crud
from app.crud import projects as project_crud
from app.models import Company, CourseClass, Insight, Post, Praise, Project, ShareLink, StaffMember, Student
from app.schema.classes import (
    ClassDetail, ClassInsight, ClassOptions, ClassProject, ClassView, InviteView, LinkView, NewClass, Option, PraiseText,
)
from app.schema.common import Email, PraiseView, ShortText
from app.services import access
from app.services.insights import analyze_projects, claim, status_of
from app.services.policy import policy_for
from app.services.protection import check_statement
from app.services.text import unique_slug

router = APIRouter(tags=["Classes"])


def class_view(db: Session, course_class: CourseClass) -> ClassView:
    projects = list(project_crud.class_projects(db, course_class.id))
    posts = project_crud.by_project(db, Post, [project.id for project in projects])
    return ClassView(
        id=course_class.id, code=course_class.code, course_name=course_class.course_name,
        ends_on=course_class.ends_on, lecturer=course_class.lecturer.name,
        company_name=course_class.company.name if course_class.company else None,
        share_level=course_class.share_level, students=len(projects),
        published=sum(post.status == "published" for post in posts.values()),
    )


@router.get("/classes", response_model=list[ClassView])
def list_classes(staff: Teacher, db: DbSession):
    return [class_view(db, item) for item in project_crud.classes_of(db, staff)]


@router.get("/classes/options", response_model=ClassOptions)
def class_options(_staff: Assistant, db: DbSession):
    lecturers = db.scalars(select(StaffMember).where(StaffMember.role == "lecturer", StaffMember.is_active)
        .order_by(StaffMember.name))
    return ClassOptions(
        lecturers=[Option(id=item.id, name=item.name) for item in lecturers],
        companies=[Option(id=item.id, name=item.name) for item in db.scalars(select(Company).order_by(Company.name))],
    )


@router.post("/classes", response_model=ClassView, status_code=201)
def create_class(command: NewClass, staff: Assistant, db: DbSession):
    lecturer = db.get(StaffMember, command.lecturer_id)
    if lecturer is None or lecturer.role != "lecturer":
        raise StudyCareError("invalid_request", "Hãy chọn giảng viên của lớp.")
    if command.company_id is not None and db.get(Company, command.company_id) is None:
        raise StudyCareError("invalid_request", "Không tìm thấy công ty đã chọn.")
    course_class = CourseClass(assistant_id=staff.id, **command.model_dump())
    db.add(course_class)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise StudyCareError("conflict", "Mã lớp này đã có.") from None
    return class_view(db, course_class)


@router.get("/classes/{class_id}", response_model=ClassDetail)
def class_detail(class_id: int, staff: Teacher, db: DbSession):
    course_class = access.class_for(db, staff, class_id)
    projects = list(project_crud.class_projects(db, class_id))
    ids = [project.id for project in projects]
    insights, praises, links, posts = (
        project_crud.by_project(db, model, ids) for model in (Insight, Praise, ShareLink, Post)
    )
    fresh: dict[int, int] = {}
    for reaction in post_crud.reactions(db, [post.id for post in posts.values()]):
        fresh[reaction.post_id] = fresh.get(reaction.post_id, 0) + (reaction.seen_at is None)

    def view(project: Project) -> ClassProject:
        insight, praise = insights.get(project.id), praises.get(project.id)
        # Link là chìa khóa vào bài của học viên, chỉ trợ giảng cần để gửi đi.
        link = links.get(project.id) if staff.role == "assistant" else None
        post = posts.get(project.id)
        return ClassProject(
            id=project.id, student_name=project.student.full_name, title=project.title,
            status=status_of(project),
            insight=ClassInsight.model_validate(insight, from_attributes=True)
            if insight and project.status == "ready" else None,
            praise=PraiseView(text=praise.text, lecturer=praise.lecturer.name) if praise else None,
            link=LinkView.model_validate(link, from_attributes=True) if link else None,
            post_status=post.status if post and post.versions else None,
            new_reactions=fresh.get(post.id, 0) if post else 0,
        )

    policy = policy_for(course_class)
    return ClassDetail(
        **class_view(db, course_class).model_dump(), share_message=policy.message,
        can_share=policy.audience is not None, projects=[view(project) for project in projects],
    )


@router.post("/classes/{class_id}/projects", status_code=201)
def add_project(
    class_id: int, staff: Assistant, db: DbSession, work: SubmittedWork,
    full_name: Annotated[ShortText, Form()], email: Annotated[Email, Form()],
    title: Annotated[str, Form(max_length=200)] = "",
) -> dict[str, int]:
    """Thêm học viên vào lớp. Chưa có bài cuối khóa thì học viên tự nộp khi mở link."""
    access.class_for(db, staff, class_id)
    title = title.strip()
    if work.closing and not title:
        raise StudyCareError("invalid_request", "Hãy đặt tên cho bài cuối khóa.")
    student = db.scalar(select(Student).where(Student.email == email))
    if student is None:
        student = Student(email=email, full_name=full_name, slug=unique_slug(full_name))
        db.add(student)
        db.flush()
    project = Project(class_id=class_id, student_id=student.id, title=title, opening_text=work.opening,
                      closing_text=work.closing, status="waiting" if work.closing else "empty")
    db.add(project)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise StudyCareError("conflict", "Học viên này đã có trong lớp.") from None
    return {"id": project.id}


@router.post("/classes/{class_id}/analyze", status_code=202)
def analyze_class(class_id: int, staff: Assistant, db: DbSession, tasks: BackgroundTasks) -> dict[str, int]:
    """Phân tích trước những bài học viên chưa mở, để giảng viên kịp nhận xét trên lớp."""
    access.class_for(db, staff, class_id)
    ids = claim(db, [project.id for project in project_crud.class_projects(db, class_id)])
    if ids:
        tasks.add_task(analyze_projects, ids)
    return {"started": len(ids)}


@router.put("/projects/{project_id}/praise", response_model=PraiseView)
def sign_praise(project_id: int, command: PraiseText, staff: Lecturer, db: DbSession):
    project = access.project_for(db, staff, project_id)
    findings = check_statement(project, command.text)
    if findings:
        raise StudyCareError("unsafe_content", "Câu này sẽ hiện cùng bài khi đăng, nên cần nói chung hơn.",
                             findings=findings)
    praise = project_crud.praise(db, project_id) or Praise(project_id=project_id)
    praise.lecturer_id, praise.text, praise.signed_at = staff.id, command.text, datetime.now(UTC)
    db.add(praise)
    db.commit()
    return PraiseView(text=praise.text, lecturer=staff.name)


@router.post("/projects/{project_id}/link", response_model=InviteView)
def send_link(project_id: int, staff: Assistant, db: DbSession):
    """Tạo link (nếu chưa có) và ghi nhận trợ giảng đã lấy link để gửi học viên."""
    project = access.project_for(db, staff, project_id)
    link = access.ensure_link(db, project)
    link.sent_at = datetime.now(UTC)
    db.commit()
    return InviteView(token=link.token, sent_at=link.sent_at, opened_at=link.opened_at, email=project.student.email,
                      code=access.student_code(project.student_id))
