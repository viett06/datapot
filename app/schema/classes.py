"""Màn hình của trợ giảng, giảng viên và Nhân sự – Đào tạo."""

from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schema.common import Command, Email, PraiseView, Sentence, ShareLevel, ShortText, StrengthView, Term


class StaffView(BaseModel):
    id: int
    name: str
    role: str
    company_name: str | None = None


class LoginRequest(Command):
    code: ShortText


class DemoLoginRequest(Command):
    staff_id: int


class StudentLogin(Command):
    email: Email
    code: ShortText


class StudentSession(BaseModel):
    token: str
    name: str


class Session(BaseModel):
    token: str
    staff: StaffView


class NewClass(Command):
    code: ShortText = Field(max_length=40)
    course_name: ShortText = Field(max_length=160)
    ends_on: date
    lecturer_id: int
    company_id: int | None = None


class Option(BaseModel):
    id: int
    name: str


class ClassOptions(BaseModel):
    lecturers: list[Option]
    companies: list[Option]


class ClassView(BaseModel):
    id: int
    code: str
    course_name: str
    ends_on: date
    lecturer: str
    company_name: str | None
    share_level: ShareLevel | None
    students: int
    published: int


class LinkView(BaseModel):
    token: str
    sent_at: datetime | None
    opened_at: datetime | None


class InviteView(LinkView):
    # Để học viên tự đăng nhập lại khi không còn giữ link.
    email: str
    code: str


class ClassInsight(BaseModel):
    progress_before: str
    progress_after: str
    strengths: list[StrengthView]
    impact: str


class ClassProject(BaseModel):
    id: int
    student_name: str
    title: str
    status: str
    insight: ClassInsight | None
    praise: PraiseView | None
    link: LinkView | None
    post_status: str | None
    new_reactions: int


class ClassDetail(ClassView):
    share_message: str
    can_share: bool
    projects: list[ClassProject]


class PraiseText(Command):
    text: Sentence


class ShareLevelChoice(Command):
    level: ShareLevel


class ShareLevelResult(BaseModel):
    withdrawn: int


class SensitiveTerms(Command):
    terms: list[Term] = Field(max_length=300)


class CompanyClass(BaseModel):
    id: int
    code: str
    course_name: str
    ends_on: date
    share_level: ShareLevel | None


class CompanyView(BaseModel):
    name: str
    sensitive_terms: list[str]
    reader_token: str
    classes: list[CompanyClass]
