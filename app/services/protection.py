"""Áp luật che và đối chiếu lên một bài cụ thể, kèm thông tin công ty của lớp."""

from app.models import Insight, Post, Praise, Project
from app.services.masking import Masker
from app.services.verification import Finding, check_post


def company_terms(project: Project) -> dict[str, list[str]]:
    company = project.course_class.company
    return {"company": [company.name], "term": list(company.sensitive_terms)} if company else {}


def masker_for(project: Project, insight: Insight | None) -> Masker:
    known = company_terms(project)
    known["student"] = [project.student.full_name, project.student.email]
    known["term"] = known.get("term", []) + (insight.sensitive_terms if insight else [])
    return Masker(known)


def allowed_names(project: Project) -> list[str]:
    """Tên học viên và giảng viên hiện cùng bài khi đăng, nên không tính là lộ."""
    names = (project.student.full_name, project.course_class.lecturer.name)
    return [part for name in names for part in (name, name.split()[-1])]


def check_version(
    project: Project, insight: Insight, praise: Praise | None, post: Post, title: str, body: str,
) -> list[Finding]:
    masker = masker_for(project, insight)
    sources = [masker.mask(project.opening_text), masker.mask(project.closing_text), post.wish]
    if insight.impact_status == "confirmed":
        sources.append(insight.impact)
    if praise:
        sources.append(praise.text)
    # Tên người, công ty tìm thấy trong bài gốc cũng không được xuất hiện lại dù viết trần.
    known = company_terms(project)
    known["term"] = known.get("term", []) + insight.sensitive_terms
    for kind in ("person", "company"):
        known[kind] = known.get(kind, []) + [item.original for item in masker.items if item.kind == kind]
    return check_post(
        f"{title}\n{body}", sources=sources, known=known, allowed=allowed_names(project),
        confirmed=post.confirmed_terms, can_reveal=project.course_class.company_id is None,
    )


def check_statement(project: Project, text: str) -> list[Finding]:
    """Câu nhận xét, tiến bộ và tác động hiện cùng bài nên cũng không được lộ dữ liệu; không xét con số."""
    findings = check_post(
        text, sources=[text], known=company_terms(project), allowed=allowed_names(project),
        confirmed=[], can_reveal=False,
    )
    return [finding for finding in findings if finding.kind != "number"]
