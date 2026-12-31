"""Bước 5: che dữ liệu, viết ba bản theo ý học viên, rồi đối chiếu với bài gốc."""

from sqlalchemy.orm import Session

from app.core.errors import StudyCareError
from app.crud import projects as project_crud
from app.models import Insight, Post, PostVersion, Praise, Project, ShareLink
from app.schema.share import DraftRequest
from app.services.ai.ports import LanguageModel, PostDrafts, PostText
from app.services.ai.prompts import CHANNEL_GUIDE, DRAFT, PURPOSES, REWRITE, REWRITE_ACTIONS, REWRITE_PARAGRAPH, TONES
from app.services.policy import EDITABLE, policy_for
from app.services.protection import check_version, masker_for
from app.services.text import paragraphs

# Đủ cho nhiều lần chỉnh, nhưng chặn vòng gọi vô hạn từ một link bị lộ.
MAX_AI_CALLS = 40


def draft_posts(db: Session, project: Project, command: DraftRequest, model: LanguageModel) -> Post:
    policy = policy_for(project.course_class)
    if policy.audience is None:
        raise StudyCareError("sharing_blocked", policy.message)
    insight, praise = project_crud.insight(db, project.id), project_crud.praise(db, project.id)
    post = project_crud.by_project(db, Post, [project.id]).get(project.id)
    if post is None:
        # Bài tự đăng: học viên bắt đầu khi trợ giảng chưa gửi lời mời cho bài này.
        link: ShareLink | None = project_crud.link(db, project.id)
        post = Post(project_id=project.id, origin="invited" if link and link.sent_at else "self",
                    audience=policy.audience, status="draft", ai_calls=0)
        db.add(post)
    elif post.status not in EDITABLE:
        raise StudyCareError("conflict", "Bài đang chờ duyệt hoặc đã đăng. Hãy rút bài trước khi soạn lại.")
    post.purpose, post.tone, post.wish = command.purpose, command.tone, command.wish
    post.confirmed_terms, post.slug = [], None
    _count_call(post)
    db.commit()  # trả kết nối về pool trong lúc chờ AI

    data = _source(project, insight, praise) | {
        "channels": {channel: CHANNEL_GUIDE[channel] for channel in policy.channels},
        "purpose": command.purpose, "purpose_note": PURPOSES[command.purpose],
        "tone": command.tone, "tone_note": TONES[command.tone],
        "pronoun": "tôi" if command.tone == "professional" else "mình",
        "wish": masker_for(project, insight).mask(command.wish),
    }
    drafts = _generate(model, data, policy.channels)
    problems = _problems(project, insight, praise, post, drafts)
    if problems:
        # Cho AI sửa đúng một lần; lỗi còn lại sẽ hiện cho học viên tự quyết định.
        drafts = _generate(model, data | {"problems": problems}, policy.channels)
    post.audience = policy.audience
    _store(db, post, drafts)
    db.commit()
    return post


def rewrite_version(
    db: Session, post: Post, version: PostVersion, action: str, paragraph: int | None, model: LanguageModel,
) -> None:
    parts = paragraphs(version.body)
    if paragraph is not None and paragraph >= len(parts):
        raise StudyCareError("invalid_request", "Không tìm thấy đoạn này. Hãy tải lại trang.")
    target = version.body if paragraph is None else parts[paragraph]
    project = post.project
    insight, praise = project_crud.insight(db, project.id), project_crud.praise(db, project.id)
    _count_call(post)
    db.commit()
    masker = masker_for(project, insight)
    # AI đếm từ kém nên cần con số cụ thể thay vì "ngắn hơn một phần ba".
    extra = {"max_words": max(8, len(target.split()) * 6 // 10)} if action == "shorter" else {}
    if paragraph is not None:
        extra["whole_post"] = masker.mask(version.body)
    text = model.generate(REWRITE if paragraph is None else REWRITE_PARAGRAPH, extra | {
        "action_id": action, "action": REWRITE_ACTIONS[action], "channel": CHANNEL_GUIDE[version.channel],
        # Học viên có thể vừa gõ thêm dữ liệu riêng, nên bản đang sửa cũng phải che.
        "title": masker.mask(version.title), "body": masker.mask(target),
        "source": masker.mask(project.closing_text),
    }, PostText)
    if paragraph is None:
        version.title, version.body = _tidy(text)
    else:
        # Chỉ thay đúng đoạn được chạm, các đoạn khác giữ nguyên từng chữ.
        parts[paragraph] = "\n".join(paragraphs(text.body)) or parts[paragraph]
        version.body = "\n\n".join(parts)
    db.commit()


def _count_call(post: Post) -> None:
    if post.ai_calls >= MAX_AI_CALLS:
        raise StudyCareError("conflict", "Bài này đã dùng hết lượt nhờ AI. Bạn vẫn sửa trực tiếp được.")
    post.ai_calls += 1


def _source(project: Project, insight: Insight, praise: Praise | None) -> dict[str, object]:
    masker = masker_for(project, insight)
    return {
        "closing": masker.mask(project.closing_text),
        "progress": {"before": masker.mask(insight.progress_before), "after": masker.mask(insight.progress_after)},
        "strengths": [masker.mask(item["text"]) for item in insight.strengths],
        # Tác động chưa được học viên xác nhận thì AI không được biết tới.
        "impact": masker.mask(insight.impact) if insight.impact_status == "confirmed" else "",
        "lecturer_comment": masker.mask(praise.text) if praise else "",
    }


def _generate(model: LanguageModel, data: dict[str, object], channels: tuple[str, ...]) -> dict[str, PostText]:
    drafts = {post.channel: post for post in model.generate(DRAFT, data, PostDrafts).posts}
    if set(drafts) != set(channels) or not all(post.title.strip() and post.body.strip() for post in drafts.values()):
        raise StudyCareError("ai_unavailable", "AI chưa viết đủ các bản. Bạn thử lại nhé.")
    return drafts


def _problems(project, insight, praise, post, drafts: dict[str, PostText]) -> list[str]:
    return [
        f"Bản {channel}, cụm \"{finding.text}\": {finding.message}"
        for channel, draft in drafts.items()
        for finding in check_version(project, insight, praise, post, draft.title, draft.body)
    ]


def _tidy(text: PostText) -> tuple[str, str]:
    return " ".join(text.title.split())[:200], text.body.strip()


def _store(db: Session, post: Post, drafts: dict[str, PostText]) -> None:
    existing = {version.channel: version for version in post.versions}
    for channel in existing.keys() - drafts.keys():
        # Lớp đổi mức chia sẻ thì các nơi đăng cũ không còn dùng được.
        post.versions.remove(existing[channel])
        db.delete(existing[channel])
    for channel, draft in drafts.items():
        version = existing.get(channel)
        if version is None:
            version = PostVersion(channel=channel)
            post.versions.append(version)
        version.title, version.body = _tidy(draft)
