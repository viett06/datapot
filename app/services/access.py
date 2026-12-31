"""Ai được làm gì: nhân sự vào bằng mã truy cập, học viên vào bằng link riêng."""

import base64
import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

from itsdangerous import BadSignature, URLSafeTimedSerializer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import StudyCareError
from app.crud import projects as project_crud
from app.models import CourseClass, Post, Project, ShareLink, StaffMember, Student
from app.services.policy import EDITABLE, policy_for

_sessions = URLSafeTimedSerializer(settings.SECRET_KEY.get_secret_value(), salt="staff-session")


def new_access_code() -> str:
    return secrets.token_urlsafe(12)


def hash_code(code: str) -> str:
    # Mã do hệ thống sinh ngẫu nhiên 96 bit nên SHA-256 là đủ, không cần thuật toán băm chậm.
    return hashlib.sha256(code.encode()).hexdigest()


def login(db: Session, code: str) -> StaffMember:
    staff = db.scalar(select(StaffMember).where(StaffMember.code_hash == hash_code(code), StaffMember.is_active))
    if staff is None:
        raise StudyCareError("unauthorized", "Mã truy cập không đúng.")
    return staff


def issue_session(staff: StaffMember) -> str:
    return _sessions.dumps(staff.id)


def staff_from_session(db: Session, token: str) -> StaffMember:
    try:
        staff_id = _sessions.loads(token, max_age=settings.SESSION_HOURS * 3600)
    except BadSignature:
        staff_id = None
    staff = db.get(StaffMember, staff_id) if staff_id else None
    if staff is None or not staff.is_active or staff.deleted_at is not None:
        raise StudyCareError("unauthorized", "Phiên đăng nhập đã hết hạn. Hãy đăng nhập lại.")
    return staff


def class_for(db: Session, staff: StaffMember, class_id: int) -> CourseClass:
    course_class = db.get(CourseClass, class_id)
    owner = {"assistant": "assistant_id", "lecturer": "lecturer_id"}[staff.role]
    if course_class is None or course_class.deleted_at is not None or getattr(course_class, owner) != staff.id:
        raise StudyCareError("not_found", "Không tìm thấy lớp này.")
    return course_class


def project_for(db: Session, staff: StaffMember, project_id: int) -> Project:
    project = db.get(Project, project_id)
    if project is None or project.deleted_at is not None:
        raise StudyCareError("not_found", "Không tìm thấy bài này.")
    class_for(db, staff, project.class_id)
    return project


def student_code(student_id: int) -> str:
    """Mã đăng nhập tám ký tự, suy ra từ SECRET_KEY nên không phải lưu và trợ giảng xem lại được khi cần."""
    key = settings.SECRET_KEY.get_secret_value().encode()
    digest = hmac.new(key, f"student-code:{student_id}".encode(), hashlib.sha256).digest()
    code = base64.b32encode(digest).decode()[:8]
    return f"{code[:4]}-{code[4:]}"


def student_login(db: Session, email: str, code: str) -> tuple[ShareLink, Student]:
    student = db.scalar(select(Student).where(Student.email == email))
    given = code.upper().replace("-", "").replace(" ", "")
    expected = student_code(student.id if student else 0).replace("-", "")
    if not hmac.compare_digest(given.encode(), expected.encode()) or student is None:
        raise StudyCareError("unauthorized", "Email hoặc mã đăng nhập không đúng.")
    newest = next(iter(project_crud.student_projects(db, student.id)), None)
    if newest is None:
        raise StudyCareError("not_found", "Bạn chưa có trong lớp nào. Hãy nhắn trợ giảng.")
    return ensure_link(db, newest), student


def ensure_link(db: Session, project: Project) -> ShareLink:
    link = project_crud.link(db, project.id)
    if link is None:
        link = ShareLink(project_id=project.id, token=secrets.token_urlsafe(24), expires_at=_link_expiry())
        db.add(link)
    elif _aware(link.expires_at) < datetime.now(UTC):
        # Link hết hạn được thay mã mới; mã cũ không bao giờ sống lại.
        link.token, link.expires_at, link.opened_at = secrets.token_urlsafe(24), _link_expiry(), None
    return link


def demo_students(db: Session) -> list[dict[str, object]]:
    """Mỗi chặng của luồng một học viên, để người trình diễn vào đúng chỗ cần cho xem."""
    projects = list(db.scalars(select(Project).options(*project_crud.PROJECT_LOADS).order_by(Project.id)))
    posts = project_crud.by_project(db, Post, [project.id for project in projects])
    stages: dict[str, dict[str, object]] = {}
    for project in projects:
        post = posts.get(project.id)
        if policy_for(project.course_class).audience is None:
            stage = "blocked"
        elif post is not None and post.status not in EDITABLE:
            stage = "published" if post.status == "published" else "review"
        else:
            stage = project.status if project.status in ("empty", "ready") else "waiting"
        stages.setdefault(stage, {"project_id": project.id, "student_name": project.student.full_name, "stage": stage})
    order = ("empty", "waiting", "ready", "review", "published", "blocked")
    return [stages[stage] for stage in order if stage in stages]


def open_link(db: Session, token: str) -> ShareLink:
    link = project_crud.link_by_token(db, token)
    if link is None:
        raise StudyCareError("unauthorized", "Link không đúng. Hãy mở lại link trợ giảng gửi, hoặc đăng nhập bằng email và mã.")
    if _aware(link.expires_at) < datetime.now(UTC):
        raise StudyCareError("link_expired", "Link đã hết hạn. Hãy đăng nhập bằng email và mã trong tin nhắn của trợ giảng.")
    return link


def touch_link(link: ShareLink) -> None:
    link.opened_at = link.opened_at or datetime.now(UTC)
    link.expires_at = _link_expiry()


def _link_expiry() -> datetime:
    return datetime.now(UTC) + timedelta(days=settings.SHARE_LINK_DAYS)


def _aware(value: datetime) -> datetime:
    # SQLite trong test trả về giờ không kèm múi giờ.
    return value if value.tzinfo else value.replace(tzinfo=UTC)
