"""Bước 7: lượt lưu và lời cảm ơn của người đọc."""

from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.crud import posts as post_crud
from app.models import Post, Reaction


def set_saved(db: Session, post: Post, visitor_id: str, saved: bool) -> int:
    reaction = _reaction(db, post, "save", visitor_id)
    if saved:
        if reaction is None:
            db.add(Reaction(post_id=post.id, kind="save", visitor_id=visitor_id))
        else:
            reaction.restore()
    elif reaction is not None:
        reaction.soft_delete()
    db.commit()
    return post_crud.save_counts(db, [post.id]).get(post.id, 0)


def thank(db: Session, post: Post, visitor_id: str, sender_name: str, message: str) -> None:
    """Mỗi người đọc gửi một lời cảm ơn cho một bài; gửi lại thì thay lời cũ."""
    reaction = _reaction(db, post, "thanks", visitor_id)
    if reaction is None:
        reaction = Reaction(post_id=post.id, kind="thanks", visitor_id=visitor_id)
        db.add(reaction)
    reaction.sender_name, reaction.message, reaction.seen_at = sender_name, message, None
    db.commit()


def mark_seen(db: Session, post_ids: list[int]) -> None:
    db.execute(update(Reaction).where(Reaction.post_id.in_(post_ids), Reaction.seen_at.is_(None))
        .values(seen_at=datetime.now(UTC)))
    db.commit()


def _reaction(db: Session, post: Post, kind: str, visitor_id: str) -> Reaction | None:
    # Khóa duy nhất vẫn tính bản ghi đã xóa mềm, nên phải tìm cả những bản ghi đó.
    return db.scalar(select(Reaction).where(
        Reaction.post_id == post.id, Reaction.kind == kind, Reaction.visitor_id == visitor_id,
    ).execution_options(include_deleted=True))
