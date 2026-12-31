"""Đối chiếu bài đã viết với bài gốc: không lộ dữ liệu, không có con số tự nghĩ ra."""

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from app.services.masking import LABELS, PLACEHOLDER, find_sensitive, normalize

_NUMBER = re.compile(r"(?<![\w.,])(\d+(?:[.,]\d+)*)(\s?%| phần trăm)?")
# "1." hoặc "2)" đầu dòng là số thứ tự, không phải số liệu.
_LIST_MARKER = re.compile(r"(?m)^\s*\d{1,2}[.)]\s")
_THOUSANDS_VI = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?")
_THOUSANDS_EN = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?")
_WORDS = {"hai": 2, "ba": 3, "bốn": 4, "sáu": 6, "bảy": 7, "tám": 8, "chín": 9, "mười": 10}


@dataclass(frozen=True)
class Finding:
    kind: str
    text: str
    message: str
    can_confirm: bool


def _value(raw: str) -> Decimal | None:
    if _THOUSANDS_VI.fullmatch(raw):
        raw = raw.replace(".", "").replace(",", ".")
    elif _THOUSANDS_EN.fullmatch(raw):
        raw = raw.replace(",", "")
    else:
        raw = raw.replace(",", ".")
    try:
        return Decimal(raw).normalize()
    except InvalidOperation:  # ví dụ ngày 31.12.2026
        return None


def _numbers(text: str) -> list[tuple[str, object, bool]]:
    """(chuỗi gốc, giá trị, có phải phần trăm) của từng con số trong văn bản."""
    text = PLACEHOLDER.sub(" ", normalize(text))
    skipped = [match.span() for match in _LIST_MARKER.finditer(text)]
    found = []
    for match in _NUMBER.finditer(text):
        if any(start <= match.start() < end for start, end in skipped):
            continue
        value = _value(match.group(1))
        found.append((match.group(0).strip(), match.group(1) if value is None else value, bool(match.group(2))))
    return found


def unknown_numbers(text: str, sources: Iterable[str]) -> list[str]:
    """Các con số trong `text` không xuất hiện ở bất kỳ nguồn nào, giữ thứ tự và bỏ trùng."""
    allowed: set[tuple[object, bool]] = set()
    for source in sources:
        allowed |= {(value, percent) for _, value, percent in _numbers(source)}
        words = set(re.findall(r"\w+", normalize(source).casefold()))
        allowed |= {(Decimal(value).normalize(), False) for word, value in _WORDS.items() if word in words}
    return list(dict.fromkeys(raw for raw, value, percent in _numbers(text) if (value, percent) not in allowed))


def is_quoted(evidence: str, source: str) -> bool:
    """Đoạn trích phải có nguyên văn trong bài (bỏ qua hoa thường và khoảng trắng)."""
    def flat(value: str) -> str:
        return " ".join(normalize(value).casefold().split()).strip(" .…\"'“”")

    return len(flat(evidence)) >= 8 and flat(evidence) in flat(source)


def _key(term: str) -> str:
    return " ".join(normalize(term).casefold().split())


def check_post(
    text: str, *, sources: Iterable[str], known: Mapping[str, Iterable[str]], allowed: Iterable[str],
    confirmed: Iterable[str], can_reveal: bool,
) -> list[Finding]:
    """Những điểm học viên phải sửa hoặc xác nhận trước khi đăng.

    `allowed` là tên được phép hiện (học viên, giảng viên). `can_reveal` là False với lớp
    doanh nghiệp: dữ liệu công ty chỉ có thể sửa đi, học viên không tự xác nhận được.
    """
    text = normalize(text)
    accepted = {_key(term) for term in confirmed}
    findings: dict[str, Finding] = {}

    for match in PLACEHOLDER.finditer(text):
        findings[match.group(0)] = Finding(
            "placeholder", match.group(0), "Chỗ này đã được che. Hãy viết lại bằng cách nói chung.", False)

    # Ký hiệu che đã báo ở trên; làm trống để tên loại ("công ty 1") không bị quét lần nữa.
    visible = rest = PLACEHOLDER.sub(lambda match: " " * len(match.group(0)), text)
    names = {_key(name) for name in allowed}
    for span in find_sensitive(visible, known):
        term = text[span.start:span.end].strip()
        rest = rest[:span.start] + " " * (span.end - span.start) + rest[span.end:]
        if _key(term) in names or (can_reveal and _key(term) in accepted):
            continue
        action = "Hãy xóa hoặc xác nhận được phép công khai." if can_reveal else "Hãy xóa hoặc nói chung chung."
        findings.setdefault(term, Finding(span.kind, term, f"Có thể lộ {LABELS[span.kind]}. {action}", can_reveal))

    for raw in unknown_numbers(rest, sources):
        if _key(raw) not in accepted:
            findings[raw] = Finding(
                "number", raw, "Con số này không có trong bài gốc. Hãy sửa, hoặc xác nhận là đúng.", True)
    return list(findings.values())
