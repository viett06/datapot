"""Bước 3: AI so bài đầu khóa với bài cuối khóa và nêu giá trị của bài."""

import logging
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

from sqlalchemy import and_, or_, update
from sqlalchemy.orm import Session

from app.core.errors import StudyCareError
from app.crud import projects as project_crud
from app.db.session import SessionLocal
from app.models import Insight, Project
from app.services.ai import language_model
from app.services.ai.ports import InsightDraft, LanguageModel
from app.services.ai.prompts import INSIGHT
from app.services.masking import PLACEHOLDER, Masker, generalize
from app.services.protection import masker_for
from app.services.verification import is_quoted, unknown_numbers

logger = logging.getLogger(__name__)
PARALLEL_CALLS = 4
# Lâu hơn thời gian chờ AI tối đa của cấu hình mặc định: chắc chắn máy chủ đã khởi động lại giữa chừng.
STUCK_AFTER = timedelta(minutes=3)


def status_of(project: Project) -> str:
    """Trạng thái để hiển thị; bài bị kẹt được coi là hỏng để người dùng bấm chạy lại."""
    updated = project.updated_at if project.updated_at.tzinfo else project.updated_at.replace(tzinfo=UTC)
    stuck = project.status == "analyzing" and updated < datetime.now(UTC) - STUCK_AFTER
    return "failed" if stuck else project.status


def claim(db: Session, project_ids: Sequence[int]) -> list[int]:
    """Giữ chỗ các bài cần phân tích, để hai người cùng bấm cũng chỉ gọi AI một lần cho mỗi bài."""
    stuck = and_(Project.status == "analyzing", Project.updated_at < datetime.now(UTC) - STUCK_AFTER)
    claimed = list(db.scalars(update(Project)
        .where(Project.id.in_(project_ids), or_(Project.status.in_(("waiting", "failed")), stuck))
        .values(status="analyzing").returning(Project.id)))
    db.commit()
    return claimed


def analyze_projects(project_ids: Sequence[int]) -> None:
    """Chạy nền sau khi phản hồi đã gửi; mỗi bài một phiên database riêng."""
    with ThreadPoolExecutor(max_workers=PARALLEL_CALLS) as pool:
        list(pool.map(_analyze_safely, project_ids))


def _analyze_safely(project_id: int) -> None:
    try:
        analyze_project(project_id, language_model())
    except Exception as error:
        # Một bài hỏng không được làm dừng cả lớp; trợ giảng thấy trạng thái và bấm chạy lại.
        reason = error.code if isinstance(error, StudyCareError) else type(error).__name__
        logger.warning("Analysis of project %s failed (%s)", project_id, reason)
        with SessionLocal.begin() as db:
            db.execute(update(Project).where(Project.id == project_id).values(status="failed"))


def analyze_project(project_id: int, model: LanguageModel) -> None:
    with SessionLocal() as db:
        project = db.get(Project, project_id)
        masker = masker_for(project, None)
        data = {"opening": masker.mask(project.opening_text), "closing": masker.mask(project.closing_text)}
    # Không giữ kết nối database trong lúc chờ AI.
    draft = grounded(model.generate(INSIGHT, data, InsightDraft), data["opening"], data["closing"])
    with SessionLocal.begin() as db:
        project = db.get(Project, project_id)
        insight = project_crud.insight(db, project_id) or Insight(project_id=project_id)
        for field, value in draft.model_dump().items():
            setattr(insight, field, value)
        insight.impact_status, insight.feels_valuable = "suggested", None
        insight.ai_source = model.source
        db.add(insight)
        project.status = "ready"


def grounded(draft: InsightDraft, opening: str, closing: str) -> InsightDraft:
    """Bỏ mọi điều AI nói mà bài không chứng minh được."""
    def supported(text: str, evidence: str) -> bool:
        return bool(text.strip()) and is_quoted(evidence, closing) and not unknown_numbers(text, [closing])

    strengths = [item for item in draft.strengths if supported(item.text, item.evidence)][:3]
    if not strengths or not draft.progress_after.strip():
        raise StudyCareError("ai_unavailable", "AI chưa tìm được điểm mạnh có căn cứ trong bài.")
    has_impact = supported(draft.impact, draft.impact_evidence)
    sources = PLACEHOLDER.sub(" ", f"{opening}\n{closing}")
    terms = [term.strip() for term in dict.fromkeys(draft.sensitive_terms)
             if len(term.strip()) > 1 and term.casefold().strip() in sources.casefold()]
    masker = Masker({"term": terms})

    def shown(text: str) -> str:
        return generalize(masker.mask(text.strip()))

    return InsightDraft(
        progress_before=shown(draft.progress_before) if opening and not unknown_numbers(
            draft.progress_before, [opening]) else "",
        progress_after=shown(draft.progress_after),
        strengths=[item.model_copy(update={"text": shown(item.text)}) for item in strengths],
        impact=shown(draft.impact) if has_impact else "",
        impact_evidence=draft.impact_evidence if has_impact else "",
        sensitive_terms=terms,
    )
