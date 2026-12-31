"""Đọc bài nộp từ link Google Docs, Slides, Sheets hoặc Drive đang chia sẻ công khai.

Máy chủ tự mở link do người dùng đưa, nên chỉ được đi tới máy của Google, kể cả khi bị chuyển hướng.
"""

import re
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from app.core.errors import StudyCareError
from app.services.documents import MAX_FILE_BYTES, extract_text

TIMEOUT_SECONDS = 20
_HOSTS = ("docs.google.com", "drive.google.com", "drive.usercontent.google.com")
_EXPORTS = {
    "document": ("https://docs.google.com/document/d/{id}/export?format=txt", "bai.txt"),
    "presentation": ("https://docs.google.com/presentation/d/{id}/export/pptx", "bai.pptx"),
    "spreadsheets": ("https://docs.google.com/spreadsheets/d/{id}/export?format=xlsx", "bai.xlsx"),
}
_EDITOR = re.compile(r"^/(document|presentation|spreadsheets)/(?:u/\d+/)?d/([\w-]{20,})(?:/|$)")
_DRIVE = re.compile(r"^/file/(?:u/\d+/)?d/([\w-]{20,})(?:/|$)")

UNSUPPORTED = "Chưa đọc được loại link này. Hãy dùng link Google Docs, Slides, Sheets, Drive, hoặc tải file lên."
PRIVATE = "Link đang để riêng tư. Hãy đổi sang “Bất kỳ ai có đường liên kết” rồi thử lại, hoặc tải file lên."


def download_target(url: str) -> tuple[str, str | None]:
    """Địa chỉ tải về và tên file; Drive tự cho biết tên file nên để trống."""
    parts = urlsplit(url.strip())
    if parts.scheme != "https":
        raise StudyCareError("invalid_file", UNSUPPORTED)
    if parts.hostname == "docs.google.com" and (match := _EDITOR.match(parts.path)):
        address, filename = _EXPORTS[match[1]]
        return address.format(id=match[2]), filename
    if parts.hostname == "drive.google.com":
        match = _DRIVE.match(parts.path)
        file_id = match[1] if match else parse_qs(parts.query).get("id", [""])[0]
        if re.fullmatch(r"[\w-]{20,}", file_id):
            return f"https://drive.google.com/uc?export=download&id={file_id}", None
    raise StudyCareError("invalid_file", UNSUPPORTED)


class _GoogleOnly(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, url):
        target = urlsplit(url)
        host = target.hostname or ""
        if host == "accounts.google.com":
            raise StudyCareError("invalid_file", PRIVATE)
        if target.scheme != "https" or not (host in _HOSTS or host.endswith(".googleusercontent.com")):
            raise StudyCareError("invalid_file", UNSUPPORTED)
        return super().redirect_request(request, response, code, message, headers, url)


def read_link(url: str) -> str:
    address, filename = download_target(url)
    try:
        with build_opener(_GoogleOnly).open(address, timeout=TIMEOUT_SECONDS) as response:
            data = response.read(MAX_FILE_BYTES + 1)
            filename = filename or response.headers.get_filename()
    except HTTPError as error:
        error.close()
        missing = error.code == 404
        raise StudyCareError("invalid_file", "Không tìm thấy tài liệu ở link này." if missing else PRIVATE) from None
    except (URLError, OSError):
        raise StudyCareError("invalid_file", "Chưa mở được link. Bạn thử lại, hoặc tải file lên.") from None
    if filename is None:  # Drive trả về trang web thay vì file
        raise StudyCareError("invalid_file", PRIVATE)
    return extract_text(filename, data)
