"""Bản mẫu chạy không cần khóa AI: chọn câu có sẵn trong bài và ghép theo khuôn.

Dùng để trình diễn luồng và chạy test. Giao diện luôn ghi rõ khi đang ở chế độ này.
"""

import re

from app.core.errors import StudyCareError
from app.services.ai.ports import ChannelPost, InsightDraft, PostDrafts, PostText, Result, Strength
from app.services.masking import PLACEHOLDER, generalize

_METHOD_WORDS = (
    "tách", "tự động", "so sánh", "phát hiện", "kết nối", "mô hình", "chuẩn hóa", "làm sạch", "gộp",
    "phân nhóm", "cảnh báo", "theo dõi", "dự báo", "đối chiếu", "xếp hạng",
)
_IMPACT_WORDS = ("bớt", "giảm", "tiết kiệm", "rút ngắn", "nhanh hơn", "thay vì", "tăng")


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [part.strip(" -•\t") for part in parts if len(part.split()) >= 4]


def _shorten(text: str, words: int = 24) -> str:
    parts = generalize(text).rstrip(".").split()
    return " ".join(parts[:words]) + ("…" if len(parts) > words else "")


def _insight(data: dict) -> InsightDraft:
    opening, closing = _sentences(data["opening"]), _sentences(data["closing"])
    impact = next((s for s in closing if re.search(r"\d", PLACEHOLDER.sub("", s))
                   and any(word in s.casefold() for word in _IMPACT_WORDS)), "")
    # Câu đầu đã là "Cuối khóa" nên không nhắc lại ở điểm mạnh.
    methods = [s for s in closing[1:] if s != impact and any(word in s.casefold() for word in _METHOD_WORDS)]
    return InsightDraft(
        progress_before=_shorten(opening[0]) if opening else "",
        progress_after=_shorten(closing[0]) if closing else "",
        strengths=[Strength(text=generalize(s), evidence=s) for s in (methods or closing[1:])[:3]],
        impact=generalize(impact), impact_evidence=impact, sensitive_terms=[],
    )


def _by_wish(strengths: list[str], wish: str) -> list[str]:
    wanted = set(re.findall(r"\w{3,}", wish.casefold()))
    return sorted(strengths, key=lambda s: -len(wanted & set(re.findall(r"\w{3,}", s.casefold()))))


def _posts(data: dict) -> PostDrafts:
    me = "tôi" if data["tone"] == "professional" else "mình"
    after = data["progress"]["after"]
    strengths, impact = _by_wish(data["strengths"], data["wish"]), data["impact"]
    opening = {
        "career": f"Đây là bài {me} muốn giới thiệu khi nói về cách {me} làm phân tích dữ liệu.",
        "tips": f"{me.capitalize()} chia sẻ lại cách làm, hy vọng ai gặp việc tương tự dùng được ngay.",
        "journey": f"Nhìn lại bài đầu khóa, {me} mới thấy mình đã đi được một đoạn.",
    }[data["purpose"]]
    ending = {
        "career": f"{me.capitalize()} sẵn sàng trao đổi thêm về cách làm và những gì học được.",
        "tips": "Bạn đang xử lý việc này theo cách nào?",
        "journey": "Bước tiếp theo là áp dụng đều đặn vào việc hằng ngày.",
    }[data["purpose"]]
    title = _shorten(impact or after, 18)
    layouts = {
        "web": [opening, impact or f"{after}.", f"Cách {me} làm:", *strengths, ending],
        "internal": [opening, impact or f"{after}.", "Phần đồng nghiệp có thể dùng lại:", *strengths, ending],
        "linkedin": [impact or f"{after}.", opening, *strengths[:2], ending],
        "email": [impact or f"{after}.", *strengths[:2], "Nếu phù hợp, mình đề xuất thử áp dụng cho nhóm."],
        "facebook": [opening, impact or f"{after}.", *strengths[:1], ending],
        "teams": [impact or f"{after}.", *strengths[:1]],
    }
    return PostDrafts(posts=[
        ChannelPost(channel=channel, title=title, body="\n\n".join(filter(None, layouts[channel])))
        for channel in data["channels"]
    ])


def _rewrite(data: dict) -> PostText:
    title, paragraphs = data["title"], [p for p in data["body"].split("\n\n") if p.strip()]
    if data["action_id"] == "reword" or ("whole_post" in data and data["action_id"] == "numbers"):
        raise StudyCareError("conflict", "Bản mẫu chưa chỉnh được kiểu này, cần nối AI.")
    if data["action_id"] == "shorter" and "whole_post" in data:
        paragraphs = [re.split(r"(?<=[.!?])\s+", paragraphs[0])[0]]
    elif data["action_id"] == "shorter":
        paragraphs = paragraphs[:max(1, round(len(paragraphs) * 2 / 3))]
    elif data["action_id"] == "professional":
        paragraphs = [re.sub(r"\bMình\b", "Tôi", re.sub(r"\bmình\b", "tôi", p)) for p in paragraphs]
    elif data["action_id"] == "warmer":
        paragraphs = [re.sub(r"\bTôi\b", "Mình", re.sub(r"\btôi\b", "mình", p)) for p in paragraphs]
    else:
        current = "\n".join(paragraphs)
        extra = next((generalize(s) for s in _sentences(data["source"])
                      if re.search(r"\d", PLACEHOLDER.sub("", s)) and generalize(s) not in current), None)
        if extra is None:
            raise StudyCareError("conflict", "Bài đã dùng hết số liệu có trong bài gốc.")
        paragraphs.insert(max(1, len(paragraphs) - 1), extra)
    return PostText(title=title, body="\n\n".join(paragraphs))


class OfflineWriter:
    source = "offline"

    def generate(self, instruction: str, data: dict[str, object], schema: type[Result]) -> Result:
        return {InsightDraft: _insight, PostDrafts: _posts, PostText: _rewrite}[schema](data)
