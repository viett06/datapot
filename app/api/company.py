"""Nhân sự – Đào tạo chọn mức chia sẻ và khai các cụm từ luôn phải che."""

from fastapi import APIRouter

from app.core.dependencies import CompanyStaff, DbSession
from app.core.errors import StudyCareError
from app.crud import projects as project_crud
from app.models import Company, CourseClass
from app.schema.classes import CompanyClass, CompanyView, SensitiveTerms, ShareLevelChoice, ShareLevelResult
from app.services.publishing import set_share_level

router = APIRouter(prefix="/company", tags=["Company"])


@router.get("", response_model=CompanyView)
def company(staff: CompanyStaff, db: DbSession):
    record = db.get(Company, staff.company_id)
    classes = project_crud.company_classes(db, record.id)
    return CompanyView(
        name=record.name, sensitive_terms=record.sensitive_terms, reader_token=record.reader_token,
        classes=[CompanyClass.model_validate(item, from_attributes=True) for item in classes],
    )


@router.put("/classes/{class_id}/share-level", response_model=ShareLevelResult)
def choose_share_level(class_id: int, command: ShareLevelChoice, staff: CompanyStaff, db: DbSession):
    course_class = db.get(CourseClass, class_id)
    if course_class is None or course_class.company_id != staff.company_id:
        raise StudyCareError("not_found", "Không tìm thấy lớp này.")
    return ShareLevelResult(withdrawn=set_share_level(db, course_class, command.level))


@router.put("/sensitive-terms", response_model=SensitiveTerms)
def update_sensitive_terms(command: SensitiveTerms, staff: CompanyStaff, db: DbSession):
    record = db.get(Company, staff.company_id)
    record.sensitive_terms = list(dict.fromkeys(command.terms))
    db.commit()
    return SensitiveTerms(terms=record.sensitive_terms)
