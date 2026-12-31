"""Đăng nhập của học viên, nhân sự và trạng thái chung của hệ thống."""

from fastapi import APIRouter
from sqlalchemy import select

from app.core.config import settings
from app.core.dependencies import DbSession, Model, Staff
from app.core.errors import StudyCareError
from app.models import Company, StaffMember
from app.schema.classes import DemoLoginRequest, LoginRequest, Session, StaffView, StudentLogin, StudentSession
from app.schema.stories import Status
from app.services import access
from app.services.ai import provider_name

router = APIRouter(tags=["Session"])


def staff_view(db: DbSession, staff: StaffMember) -> StaffView:
    company = db.get(Company, staff.company_id) if staff.company_id else None
    return StaffView(id=staff.id, name=staff.name, role=staff.role, company_name=company.name if company else None)


@router.get("/status", response_model=Status)
def status(model: Model):
    return Status(ai=provider_name(), ai_source=model.source, demo=settings.DEMO_MODE)


@router.post("/session", response_model=Session)
def login(command: LoginRequest, db: DbSession):
    staff = access.login(db, command.code)
    return Session(token=access.issue_session(staff), staff=staff_view(db, staff))


@router.post("/session/student", response_model=StudentSession)
def student_login(command: StudentLogin, db: DbSession):
    link, student = access.student_login(db, command.email, command.code)
    db.commit()
    return StudentSession(token=link.token, name=student.full_name)


@router.get("/session", response_model=StaffView)
def me(staff: Staff, db: DbSession):
    return staff_view(db, staff)


@router.get("/session/demo", response_model=list[StaffView])
def demo_accounts(db: DbSession):
    if not settings.DEMO_MODE:
        return []
    return [staff_view(db, staff) for staff in
            db.scalars(select(StaffMember).where(StaffMember.is_active).order_by(StaffMember.id))]


@router.post("/session/demo", response_model=Session)
def demo_login(command: DemoLoginRequest, db: DbSession):
    staff = db.get(StaffMember, command.staff_id) if settings.DEMO_MODE else None
    if staff is None or not staff.is_active:
        raise StudyCareError("not_found", "Chế độ trình diễn đang tắt.")
    return Session(token=access.issue_session(staff), staff=staff_view(db, staff))
