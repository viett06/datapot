"""Trang của học viên, mở bằng link trợ giảng gửi."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

from app.schema.common import (
    Command, FindingView, OptionalText, PraiseView, Sentence, StrengthView, Term, VersionView,
)


class ValueAnswer(Command):
    feels_valuable: bool


class ImpactAnswer(Command):
    status: Literal["confirmed", "removed"]
    text: Sentence | None = None


class DraftRequest(Command):
    purpose: Literal["career", "tips", "journey"]
    tone: Literal["friendly", "professional", "concise"]
    wish: OptionalText = ""


class VersionEdit(Command):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    body: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=6000)]
    confirmed_terms: list[Term] = Field(default_factory=list, max_length=50)


class RewriteRequest(Command):
    action: Literal["shorter", "warmer", "professional", "numbers", "reword"]
    # Bỏ trống thì chỉnh cả bài; có số thì chỉ chỉnh đoạn học viên vừa chạm.
    paragraph: int | None = Field(default=None, ge=0, le=200)


class DemoStudent(BaseModel):
    project_id: int
    student_name: str
    # Học viên này đang ở chặng nào: empty, waiting, ready, blocked, review, published.
    stage: str


class DemoEntry(Command):
    project_id: int


class SubmitRequest(Command):
    consent: bool
    confirmed_terms: list[Term] = Field(default_factory=list, max_length=50)
    # Thời gian học viên thật sự thao tác, trình duyệt đo và bỏ qua lúc chuyển tab.
    active_seconds: int = Field(ge=0, le=86_400)


class InsightView(BaseModel):
    progress_before: str
    progress_after: str
    strengths: list[StrengthView]
    impact: str
    impact_evidence: str
    impact_status: str
    feels_valuable: bool | None


class CheckedVersion(VersionView):
    findings: list[FindingView]


class ShareLevelView(BaseModel):
    audience: str | None
    # Ai xem bài kế tiếp sau khi học viên duyệt.
    next_status: str | None
    message: str


class PostView(BaseModel):
    id: int
    status: str
    audience: str
    purpose: str
    tone: str
    wish: str
    slug: str | None
    confirmed_terms: list[str]
    versions: list[CheckedVersion]
    can_edit: bool
    can_copy: bool
    review_note: str
    saves: int


class ThanksView(BaseModel):
    sender_name: str
    message: str
    created_at: datetime
    is_new: bool


class MaskedView(BaseModel):
    original: str
    placeholder: str


class ProjectView(BaseModel):
    id: int
    title: str
    course_name: str
    lecturer: str
    status: str
    # Đã có bài đầu khóa thì học viên chỉ cần nộp bài cuối khóa.
    has_opening: bool
    can_submit: bool
    policy: ShareLevelView
    # Chỉ có khi AI đã phân tích xong bản đang nộp.
    insight: InsightView | None
    praise: PraiseView | None
    # Những gì trong bài gốc được thay bằng ký hiệu trước khi gửi cho AI.
    masked: list[MaskedView]
    channels: list[str]
    post: PostView | None
    thanks: list[ThanksView]
    new_reactions: int


class SharePage(BaseModel):
    student_name: str
    student_slug: str
    current_project_id: int
    projects: list[ProjectView]
