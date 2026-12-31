"""Phụ thuộc dùng chung cho router: phiên database, nhân sự đang đăng nhập, link học viên."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, File, Form, Header, UploadFile
from sqlalchemy.orm import Session

from app.core.errors import StudyCareError
from app.db.session import SessionLocal
from app.models import ShareLink, StaffMember
from app.services import access
from app.services.ai import language_model
from app.services.ai.ports import LanguageModel
from app.services.documents import MAX_FILE_BYTES, clean_text, extract_text
from app.services.links import read_link


def get_db() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session


DbSession = Annotated[Session, Depends(get_db)]
Model = Annotated[LanguageModel, Depends(language_model)]


def current_staff(db: DbSession, authorization: Annotated[str, Header()] = "") -> StaffMember:
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        raise StudyCareError("unauthorized", "Bạn cần đăng nhập.")
    return access.staff_from_session(db, token)


Staff = Annotated[StaffMember, Depends(current_staff)]


def staff_with(*roles: str) -> Callable[[StaffMember], StaffMember]:
    def check(staff: Staff) -> StaffMember:
        if staff.role not in roles:
            raise StudyCareError("forbidden", "Vai trò của bạn không dùng được chức năng này.")
        return staff

    return check


Assistant = Annotated[StaffMember, Depends(staff_with("assistant"))]
Lecturer = Annotated[StaffMember, Depends(staff_with("lecturer"))]
Teacher = Annotated[StaffMember, Depends(staff_with("assistant", "lecturer"))]
CompanyStaff = Annotated[StaffMember, Depends(staff_with("company"))]
Reviewer = Annotated[StaffMember, Depends(staff_with("marketing", "company"))]
Datapot = Annotated[StaffMember, Depends(staff_with("marketing", "assistant"))]


def current_link(db: DbSession, x_share_token: Annotated[str, Header()] = "") -> ShareLink:
    return access.open_link(db, x_share_token)


Link = Annotated[ShareLink, Depends(current_link)]


@dataclass(frozen=True)
class Work:
    """Phần chữ của bài nộp; chuỗi rỗng khi người gửi không đưa bài đó."""

    opening: str
    closing: str


def submitted_work(
    opening_text: Annotated[str, Form()] = "", closing_text: Annotated[str, Form()] = "",
    opening_url: Annotated[str, Form(max_length=2000)] = "", closing_url: Annotated[str, Form(max_length=2000)] = "",
    opening_file: Annotated[UploadFile | None, File()] = None,
    closing_file: Annotated[UploadFile | None, File()] = None,
) -> Work:
    return Work(_read(opening_file, opening_url, opening_text), _read(closing_file, closing_url, closing_text))


def _read(file: UploadFile | None, url: str, text: str) -> str:
    if file is not None and file.filename:
        return extract_text(file.filename, file.file.read(MAX_FILE_BYTES + 1))
    if url.strip():
        return read_link(url)
    return clean_text(text) if text.strip() else ""


SubmittedWork = Annotated[Work, Depends(submitted_work)]
