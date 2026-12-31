"""Tìm và che dữ liệu nhạy cảm trước khi gửi cho AI: tên, tiền, liên hệ, mã số.

Chạy cục bộ bằng luật, không gọi mạng. Khi hai vùng chồng nhau thì che cả phần gộp,
vì che thừa chỉ làm câu kém rõ còn che thiếu là lộ dữ liệu.
"""

import re
import unicodedata
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

LABELS = {
    "student": "học viên",
    "company": "công ty",
    "term": "thông tin riêng",
    "contact": "liên hệ",
    "money": "số tiền",
    "id": "mã số",
    "person": "người",
}
# Thứ tự ưu tiên khi đặt tên cho một vùng gộp từ nhiều loại.
PRIORITY = {kind: index for index, kind in enumerate(LABELS)}

_LETTERS = [chr(code) for code in (*range(0x41, 0x250), *range(0x1EA0, 0x1EFA))]
_UPPER = "".join(char for char in _LETTERS if char.isupper())
_CAP = rf"[{_UPPER}][^\W\d_]*"

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_PHONE = re.compile(r"(?<![\w.,])(?:\+84|0)(?:[\s.\-]?\d){9,10}(?![\d])")
_ID = re.compile(r"(?<![\w.,])\d{9,16}(?![\w])")

_CURRENCY = r"(?:đồng|vnđ|vnd|usd|eur|đô la|đô|đ|₫|\$|€)"
_SCALE = r"(?:nghìn tỷ|nghìn tỉ|trăm triệu|chục triệu|tỷ|tỉ|triệu|nghìn|ngàn|tr|million|billion|thousand)"
_AMOUNT = r"\d+(?:[.,]\d+)*"
# "2 triệu dòng dữ liệu" là quy mô dữ liệu, không phải tiền.
_COUNTED = (
    r"(?:dòng|bản ghi|giao dịch|khách|đơn|lượt|người|sản phẩm|mã|hóa đơn|hoá đơn|record|row|sku|"
    r"bước|tệp|file|nhân viên|học viên|cửa hàng|lần)"
)
_MONEY = re.compile(
    rf"[$€£₫]\s?{_AMOUNT}(?:\s?(?:{_SCALE}|[kmb])\b)?"
    rf"|(?<![\w.,]){_AMOUNT}\s?{_SCALE}(?:\s\d+)?\s?{_CURRENCY}(?!\w)"
    rf"|(?<![\w.,]){_AMOUNT}\s?{_CURRENCY}(?!\w)"
    rf"|(?<![\w.,]){_AMOUNT}\s?{_SCALE}(?!\w)(?!\s+{_COUNTED})(?:\s\d+(?!\w))?",
    re.IGNORECASE,
)

# Ngành nghề hay đứng giữa "Công ty" và tên riêng, viết hoa hay viết thường đều có.
_SECTOR = (
    r"(?i:mỹ phẩm|thực phẩm|dược phẩm|dược|đồ uống|nước giải khát|sữa|cà phê|nông sản|thủy sản|xây dựng|vật liệu xây dựng|"
    r"bất động sản|nội thất|gia dụng|điện tử|điện máy|điện lực|viễn thông|công nghệ|phần mềm|thiết bị|y tế|giáo dục|"
    r"thời trang|may mặc|dệt may|giày da|vận tải|kho vận|giao nhận|du lịch|bảo hiểm|chứng khoán|tài chính|đầu tư|phát triển|"
    r"tư vấn|truyền thông|quảng cáo|phân phối|xuất nhập khẩu|cơ khí|năng lượng|hóa chất|bao bì)"
)
# Từ thường gặp ngay sau tên công ty, để "Công ty Fahasa dùng Power BI" không bị che luôn "Power BI".
_AFTER_NAME = (
    r"(?:dùng|có|là|đã|đang|sẽ|và|với|tại|ở|của|cho|cần|từ|qua|bằng|theo|trên|trong|vào|về|lên|nhờ|mua|bán|thuê|chọn|xem|mở|"
    r"chạy|gồm|hoặc|hay|do|bị|được|khi|nếu|vì|để|sang|ra|nhập|gửi)"
)
_COMPANY = re.compile(
    r"\b(?:[Cc]ông ty|CÔNG TY|[Cc]ty|[Tt]ập đoàn|[Nn]gân hàng|[Cc]huỗi|[Ss]iêu thị|[Bb]ệnh viện|[Nn]hà máy)"
    r"(?:\s+(?:TNHH|CP|[Cc]ổ phần|MTV|TMCP|[Mm]ột thành viên|[Tt]hương mại|[Dd]ịch vụ|[Ss]ản xuất|[Bb]án lẻ|"
    rf"{_SECTOR}|và|&))*"
    # Từ ghép viết hoa chữ đầu mà không có trong danh sách trên, ví dụ "Gạch men Thanh Hà".
    rf"(?:\s+{_CAP}\s+(?!{_AFTER_NAME}\b)[^\W\d_{_UPPER}]+(?=\s+[{_UPPER}]))*"
    rf"(?:\s+[{_UPPER}\d][\w&.\-]*(?<![.\-]))+"
)

_SURNAMES = (
    "Nguyễn|Trần|Lê|Phạm|Hoàng|Huỳnh|Phan|Vũ|Võ|Đặng|Bùi|Đỗ|Hồ|Ngô|Dương|Lý|Đinh|Trịnh|Đoàn|Lương|"
    "Lưu|Tạ|Tô|Hà|Cao|Thái|Mai|Trương|Tống|Châu|Quách|Vương|Đào|Kiều|Tăng|La|Lâm|Nghiêm|Triệu"
)
_CLEAR_SURNAMES = "Nguyễn|Trần|Phạm|Huỳnh|Trịnh|Trương|Bùi|Đặng|Đỗ"
_PERSON_TITLED = re.compile(
    rf"\b(?:[Aa]nh|[Cc]hị|[Ôô]ng|[Bb]à|[Cc]ô|[Cc]hú|[Tt]hầy|[Bb]ác|[Ss]ếp|Mr|Ms|Mrs)\.?\s+({_CAP}(?:\s+{_CAP}){{0,3}})"
)
_PERSON_NAMED = re.compile(rf"\b(?:(?:{_SURNAMES})(?:\s+{_CAP}){{2,3}}|(?:{_CLEAR_SURNAMES})\s+{_CAP})\b")
_NOT_PEOPLE = re.compile(r"\b(?:Hồ Chí Minh|Hồ Gươm|Hồ Tây|Hà Nội|Hà Nam|Hà Tĩnh|Thái Nguyên|Thái Bình|Lâm Đồng)\b")


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    kind: str


@dataclass(frozen=True)
class MaskedItem:
    placeholder: str
    kind: str
    original: str


@dataclass(frozen=True)
class MaskedText:
    text: str
    items: tuple[MaskedItem, ...]


def normalize(text: str) -> str:
    """Đưa về một dạng Unicode để "Nguyễn" gõ kiểu nào cũng khớp nhau."""
    return unicodedata.normalize("NFC", text)


def term_pattern(term: str, *, ignore_case: bool = True) -> re.Pattern[str]:
    words = r"\s+".join(re.escape(word) for word in normalize(term).split())
    return re.compile(rf"(?<!\w){words}(?!\w)", re.IGNORECASE if ignore_case else 0)


def find_sensitive(text: str, known: Mapping[str, Iterable[str]] | None = None) -> list[Span]:
    """Các vùng nhạy cảm không chồng nhau, theo thứ tự xuất hiện. `text` phải đã normalize."""
    spans: list[Span] = []
    for kind, terms in (known or {}).items():
        for term in terms:
            if term.strip():
                # Tên riêng một chữ ("Lan") chỉ khớp đúng hoa thường, để không che nhầm "lan tỏa".
                exact = kind in ("person", "student") and " " not in term.strip()
                spans += [Span(*match.span(), kind) for match in term_pattern(term, ignore_case=not exact).finditer(text)]
    for kind, pattern in (("contact", _EMAIL), ("contact", _PHONE), ("money", _MONEY), ("id", _ID), ("company", _COMPANY)):
        spans += [Span(*match.span(), kind) for match in pattern.finditer(text)]
    places = [match.span() for match in _NOT_PEOPLE.finditer(text)]
    for pattern, group in ((_PERSON_TITLED, 1), (_PERSON_NAMED, 0)):
        for match in pattern.finditer(text):
            start, end = match.span(group)
            if not any(start < place_end and place_start < end for place_start, place_end in places):
                spans.append(Span(start, end, "person"))
    return _merge(spans)


def _merge(spans: list[Span]) -> list[Span]:
    merged: list[Span] = []
    for span in sorted(spans, key=lambda item: (item.start, -item.end)):
        if merged and span.start < merged[-1].end:
            last = merged[-1]
            kind = min(last.kind, span.kind, key=PRIORITY.__getitem__)
            merged[-1] = Span(last.start, max(last.end, span.end), kind)
        else:
            merged.append(span)
    return merged


class Masker:
    """Che nhiều đoạn văn bằng cùng một bảng ký hiệu, để "[công ty 1]" luôn chỉ một công ty."""

    def __init__(self, known: Mapping[str, Iterable[str]] | None = None):
        self._known = {kind: tuple(terms) for kind, terms in (known or {}).items()}
        self._items: dict[tuple[str, str], MaskedItem] = {}

    @property
    def items(self) -> tuple[MaskedItem, ...]:
        return tuple(self._items.values())

    def mask(self, text: str) -> str:
        text = normalize(text)
        parts, cursor = [], 0
        for span in find_sensitive(text, self._known):
            parts += [text[cursor:span.start], self._placeholder(span.kind, text[span.start:span.end])]
            cursor = span.end
        return "".join([*parts, text[cursor:]])

    def _placeholder(self, kind: str, original: str) -> str:
        key = (kind, " ".join(original.casefold().split()))
        if key not in self._items:
            number = 1 + sum(existing == kind for existing, _ in self._items)
            self._items[key] = MaskedItem(f"[{LABELS[kind]} {number}]", kind, original)
        return self._items[key].placeholder


PLACEHOLDER = re.compile(rf"\[({'|'.join(LABELS.values())}) \d+\]")
_GENERAL = {
    "học viên": "mình", "công ty": "công ty", "thông tin riêng": "thông tin nội bộ", "liên hệ": "thông tin liên hệ",
    "số tiền": "một khoản đáng kể", "mã số": "một mã số", "người": "đồng nghiệp",
}


def generalize(text: str) -> str:
    """Đổi ký hiệu che thành cách nói chung để câu đọc được tự nhiên."""
    return PLACEHOLDER.sub(lambda match: _GENERAL[match.group(1)], text)
