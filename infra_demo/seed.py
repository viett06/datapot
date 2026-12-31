"""Nạp dữ liệu trình diễn. Chạy lại nhiều lần không tạo bản ghi trùng và không ghi đè thao tác đã làm.

    python -m infra_demo.seed
"""

import secrets
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, text

from app.db.session import SessionLocal
from app.models import (
    Company, CourseClass, Insight, Post, PostVersion, Praise, Project, Reaction, ShareLink, StaffMember, Student,
)
from app.services.access import hash_code, new_access_code
from app.services.text import unique_slug
from infra_demo.content import CLASSES, COMPANIES, PROJECTS, STAFF


def ensure(db, model, lookup: dict, **values):
    """Trả về (bản ghi, vừa tạo hay không) theo khóa nghiệp vụ."""
    record = db.scalar(select(model).filter_by(**lookup).execution_options(include_deleted=True))
    if record is not None:
        return record, False
    record = model(**lookup, **values)
    db.add(record)
    db.flush()
    return record, True


def seed(db) -> dict[str, int]:
    if db.get_bind().dialect.name == "postgresql":
        db.execute(text("SELECT pg_advisory_xact_lock(hashtext('studycare-demo'))"))
    now = datetime.now(UTC)
    companies = {
        item["code"]: ensure(db, Company, {"code": item["code"]}, name=item["name"],
                             sensitive_terms=item["sensitive_terms"], reader_token=secrets.token_urlsafe(24))[0]
        for item in COMPANIES
    }
    staff = {
        # Mã ngẫu nhiên không ai biết: tài khoản mẫu chỉ vào được qua DEMO_MODE.
        item["key"]: ensure(
            db, StaffMember, {"name": item["name"], "role": item["role"]}, code_hash=hash_code(new_access_code()),
            company_id=companies[item["company"]].id if "company" in item else None)[0]
        for item in STAFF
    }
    classes = {
        item["code"]: ensure(
            db, CourseClass, {"code": item["code"]}, course_name=item["course_name"],
            ends_on=(now + timedelta(days=item["days_left"])).date(), share_level=item["share_level"],
            company_id=companies[item["company"]].id if item["company"] else None,
            lecturer_id=staff["lecturer"].id, assistant_id=staff["assistant"].id)[0]
        for item in CLASSES
    }
    created = sum(_project(db, item, classes[item["class"]], staff["lecturer"], now) for item in PROJECTS)
    return {"classes": len(classes), "projects": len(PROJECTS), "new_projects": created}


def _project(db, item: dict, course_class: CourseClass, lecturer: StaffMember, now: datetime) -> bool:
    student, _ = ensure(db, Student, {"email": item["email"]}, full_name=item["student"],
                        slug=unique_slug(item["student"]))
    analyzed, done = item["stage"] in ("ready", "published"), item["stage"] == "published"
    project, created = ensure(
        db, Project, {"class_id": course_class.id, "student_id": student.id}, title=item["title"],
        opening_text=item["opening"], closing_text=item["closing"], status="ready" if analyzed else item["stage"])
    if not created or not analyzed:
        return created

    ended = datetime.combine(course_class.ends_on, datetime.min.time(), UTC) + timedelta(hours=14)
    db.add_all([
        # Bài chưa đăng thì để học viên tự xác nhận tác động khi mở link.
        Insight(project_id=project.id, **item["insight"], impact_status="confirmed" if done else "suggested",
                feels_valuable=True if done else None, ai_source="demo"),
        Praise(project_id=project.id, lecturer_id=lecturer.id, text=item["praise"], signed_at=ended),
        ShareLink(project_id=project.id, token=secrets.token_urlsafe(24), expires_at=now + timedelta(days=60),
                  sent_at=ended, opened_at=ended if done else None),
    ])
    if not done:
        return True
    content = {key: value for key, value in item["post"].items() if isinstance(value, tuple)}
    audience = "internal" if "internal" in content else "public"
    post = Post(
        project_id=project.id, slug=unique_slug(content["internal" if audience == "internal" else "web"][0]),
        audience=audience, origin="invited", status="published", purpose=item["post"]["purpose"],
        tone=item["post"]["tone"], active_seconds=item["post"]["seconds"], consented_at=ended,
        published_at=ended + timedelta(hours=3),
        versions=[PostVersion(channel=channel, title=title, body=body) for channel, (title, body) in content.items()],
    )
    db.add(post)
    db.flush()
    db.add_all(Reaction(post_id=post.id, kind="save", visitor_id=str(uuid.uuid4())) for _ in range(item["saves"]))
    db.add_all(Reaction(post_id=post.id, kind="thanks", visitor_id=str(uuid.uuid4()), sender_name=name, message=message)
               for name, message in item["thanks"])
    return True


def main() -> None:
    with SessionLocal.begin() as db:
        print(seed(db))


if __name__ == "__main__":
    main()
