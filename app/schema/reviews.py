from datetime import datetime
from typing import Literal

from pydantic import BaseModel, model_validator

from app.schema.common import Command, FindingView, OptionalText, PraiseView, VersionView


class ReviewDecision(Command):
    decision: Literal["approved", "changes_requested", "taken_down"]
    reason: Literal["data_leak", "quality", "company_policy"] | None = None
    note: OptionalText = ""

    @model_validator(mode="after")
    def explain_refusals(self) -> "ReviewDecision":
        if self.decision != "approved" and (self.reason is None or not self.note):
            raise ValueError("Cần chọn lý do và ghi chú để học viên biết phải sửa gì.")
        return self


class ReviewItem(BaseModel):
    id: int
    status: str
    student_name: str
    course_name: str
    company_name: str | None
    slug: str | None
    submitted_at: datetime | None
    version: VersionView
    praise: PraiseView | None
    impact: str
    findings: list[FindingView]
    confirmed_terms: list[str]


class ReviewQueue(BaseModel):
    waiting: list[ReviewItem]
    published: list[ReviewItem]
