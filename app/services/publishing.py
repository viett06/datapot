"""Bước 6: chốt an toàn và vòng đời của bài, từ lúc học viên bấm đăng tới lúc gỡ."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core.errors import StudyCareError
from app.crud import posts as post_crud
from app.crud import projects as project_crud
from app.models import CourseClass, Post, PostVersion, Review, StaffMember
from app.schema.reviews import ReviewDecision
from app.schema.share import SubmitRequest
from app.services.drafting import EDITABLE
from app.services.policy import CHANNELS, policy_for
from app.services.protection import check_statement, check_version
from app.services.text import unique_slug
from app.services.verification import Finding


def primary_version(post: Post) -> PostVersion:
    """Bản được đăng (web hoặc trang nội bộ); các bản còn lại để học viên tự sao chép."""
    channel = CHANNELS[post.audience][0]
    return next(version for version in post.versions if version.channel == channel)


def findings_of(db: Session, post: Post, version: PostVersion) -> list[Finding]:
    project = post.project
    return check_version(project, project_crud.insight(db, project.id), project_crud.praise(db, project.id),
                         post, version.title, version.body)


def submit(db: Session, post: Post, command: SubmitRequest) -> None:
    """Học viên đồng ý và gửi bài. Không qua được một điều kiện nào thì bài không rời khỏi bản nháp."""
    if post.status not in EDITABLE or not post.versions:
        raise StudyCareError("conflict", "Bài này đã được gửi hoặc chưa soạn xong.")
    policy = policy_for(post.project.course_class)
    if policy.audience is None:
        raise StudyCareError("sharing_blocked", policy.message)
    if policy.audience != post.audience:
        raise StudyCareError("conflict", "Công ty vừa đổi mức chia sẻ. Hãy soạn lại bài theo mức mới.")
    if not command.consent:
        raise StudyCareError("consent_required", "Bạn cần đồng ý chia sẻ trước khi đăng.")

    post.confirmed_terms = command.confirmed_terms
    version = primary_version(post)
    _require_safe(db, post, version)
    now = datetime.now(UTC)
    post.slug = unique_slug(version.title)
    post.consented_at, post.active_seconds = now, command.active_seconds
    post.status = policy.next_status
    post.published_at = now if post.status == "published" else None
    db.commit()


def withdraw(db: Session, post: Post) -> None:
    if post.status in EDITABLE:
        raise StudyCareError("conflict", "Bài này chưa được đăng.")
    post.status, post.published_at, post.consented_at = "withdrawn", None, None
    db.commit()


def review(db: Session, staff: StaffMember, post: Post, command: ReviewDecision) -> None:
    _require_reviewer(staff, post)
    waiting = {"marketing": "marketing_review", "company": "company_review"}[staff.role]
    if command.decision == "taken_down":
        if post.status != "published":
            raise StudyCareError("conflict", "Bài này không còn hiển thị.")
        post.status, post.published_at = "changes_requested", None
    else:
        if post.status != waiting:
            raise StudyCareError("conflict", "Bài này đã được xử lý hoặc không chờ bạn duyệt.")
        if command.decision == "changes_requested":
            post.status = "changes_requested"
        else:
            _approve(db, staff, post)
    db.add(Review(post_id=post.id, staff_id=staff.id, **command.model_dump()))
    db.commit()


def _approve(db: Session, staff: StaffMember, post: Post) -> None:
    # Kiểm tra lại: từ lúc gửi tới lúc duyệt, công ty có thể đã đổi mức hoặc thêm cụm cần che.
    if policy_for(post.project.course_class).audience != post.audience:
        raise StudyCareError("sharing_blocked", "Mức chia sẻ của lớp không còn cho phép đăng bài này.")
    _require_safe(db, post, primary_version(post))
    if staff.role == "company":
        post.status = "marketing_review"
    else:
        post.status, post.published_at = "published", datetime.now(UTC)


def set_share_level(db: Session, course_class: CourseClass, level: str) -> int:
    """Đổi mức chia sẻ của lớp; bài không còn hợp mức mới thì gỡ ngay. Trả về số bài bị gỡ."""
    if course_class.share_level == level:
        return 0
    course_class.share_level = level
    policy = policy_for(course_class)
    withdrawn = 0
    for post in post_crud.active_in_class(db, course_class.id):
        if post.audience != policy.audience:
            post.status, post.published_at = "withdrawn", None
            withdrawn += 1
        elif post.status == "marketing_review" and level == "public_review":
            post.status = "company_review"
    db.commit()
    return withdrawn


def _require_reviewer(staff: StaffMember, post: Post) -> None:
    if staff.role == "company":
        allowed = post.project.course_class.company_id == staff.company_id
    else:
        allowed = post.audience == "public"
    if not allowed:
        raise StudyCareError("not_found", "Không tìm thấy bài này.")


def _require_safe(db: Session, post: Post, version: PostVersion) -> None:
    project = post.project
    insight, praise = project_crud.insight(db, project.id), project_crud.praise(db, project.id)
    shown = [insight.progress_before, insight.progress_after, praise.text if praise else ""]
    if insight.impact_status == "confirmed":
        shown.append(insight.impact)
    findings = findings_of(db, post, version) + check_statement(project, "\n".join(shown))
    if findings:
        raise StudyCareError(
            "unsafe_content", "Bài còn chỗ cần xem lại trước khi đăng.", channel=version.channel, findings=findings)
