"""Mức chia sẻ của lớp quyết định bài đi tới đâu và ai duyệt."""

from dataclasses import dataclass

from app.models import CourseClass
from app.services.ai.ports import Channel

CHANNELS: dict[str, tuple[Channel, ...]] = {
    "public": ("web", "linkedin", "facebook"),
    "internal": ("internal", "teams", "email"),
}


# Học viên còn sửa được bài ở các trạng thái này.
EDITABLE = ("draft", "changes_requested", "withdrawn")


@dataclass(frozen=True)
class Policy:
    # None: chưa được đăng ở đâu cả.
    audience: str | None
    # Trạng thái bài nhận ngay sau khi học viên bấm đăng.
    next_status: str | None
    message: str

    @property
    def channels(self) -> tuple[Channel, ...]:
        return CHANNELS[self.audience] if self.audience else ()


OPEN_CLASS = Policy("public", "marketing_review", "Bài lên web Datapot sau khi Marketing duyệt.")
UNDECIDED = Policy(None, None, "Công ty chưa chọn mức chia sẻ cho lớp này nên chưa đăng được bài.")
LEVELS = {
    "blocked": Policy(None, None, "Công ty chọn không chia sẻ bài của lớp này. Bạn vẫn giữ được lời nhận xét."),
    "internal": Policy("internal", "published", "Bài chỉ hiện trong trang nội bộ của công ty."),
    "public_review": Policy("public", "company_review", "Công ty duyệt trước, sau đó Marketing duyệt lên web Datapot."),
    "public": Policy("public", "marketing_review", "Bài lên web Datapot sau khi Marketing duyệt, không nêu tên công ty."),
}


def policy_for(course_class: CourseClass) -> Policy:
    if course_class.company_id is None:
        return OPEN_CLASS
    return LEVELS.get(course_class.share_level, UNDECIDED)
