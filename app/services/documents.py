"""Lấy phần chữ từ file bài nộp. File gốc không được lưu lại."""

import io
from pathlib import PurePath

from app.core.errors import StudyCareError
from app.services.masking import normalize

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_CHARACTERS = 40_000
SHEET_ROWS = 40


def _pdf(data: bytes) -> str:
    from pypdf import PdfReader
    return "\n\n".join(page.extract_text() for page in PdfReader(io.BytesIO(data)).pages)


def _docx(data: bytes) -> str:
    from docx import Document
    document = Document(io.BytesIO(data))
    cells = (" | ".join(cell.text for cell in row.cells) for table in document.tables for row in table.rows)
    return "\n".join([*(paragraph.text for paragraph in document.paragraphs), *cells])


def _pptx(data: bytes) -> str:
    from pptx import Presentation
    lines = []
    for number, slide in enumerate(Presentation(io.BytesIO(data)).slides, 1):
        lines.append(f"Trang {number}")
        for shape in slide.shapes:
            if shape.has_text_frame:
                lines.append(shape.text_frame.text)
            elif shape.has_table:
                lines += [" | ".join(cell.text for cell in row.cells) for row in shape.table.rows]
        if slide.has_notes_slide:
            lines.append(slide.notes_slide.notes_text_frame.text)
    return "\n".join(lines)


def _xlsx(data: bytes) -> str:
    from openpyxl import load_workbook
    lines = []
    for sheet in load_workbook(io.BytesIO(data), read_only=True, data_only=True).worksheets:
        lines.append(f"Trang tính {sheet.title}")
        for index, row in enumerate(sheet.iter_rows(values_only=True)):
            if index == SHEET_ROWS:
                lines.append(f"(chỉ đọc {SHEET_ROWS} dòng đầu của trang tính này)")
                break
            if any(value is not None for value in row):
                lines.append(" | ".join("" if value is None else str(value) for value in row))
    return "\n".join(lines)


READERS = {
    ".pdf": _pdf, ".docx": _docx, ".pptx": _pptx, ".xlsx": _xlsx,
    ".txt": lambda data: data.decode("utf-8-sig"), ".md": lambda data: data.decode("utf-8-sig"),
}


def extract_text(filename: str, data: bytes) -> str:
    reader = READERS.get(PurePath(filename).suffix.lower())
    if reader is None:
        raise StudyCareError("invalid_file", "Chỉ nhận file PDF, Word, PowerPoint, Excel, TXT hoặc MD.")
    if len(data) > MAX_FILE_BYTES:
        raise StudyCareError("invalid_file", "File lớn hơn 10 MB. Hãy nén ảnh hoặc dán phần chữ của bài.")
    try:
        text = reader(data)
    except Exception:  # các thư viện đọc file ném nhiều loại lỗi khác nhau khi file hỏng
        raise StudyCareError("invalid_file", f"Không đọc được file {PurePath(filename).name}.") from None
    return clean_text(text)


def clean_text(text: str) -> str:
    lines = (" ".join(line.split()) for line in normalize(text.replace("\x00", "")).splitlines())
    text = "\n".join(line for line in lines if line)
    if len(text) < 40:
        raise StudyCareError("invalid_file", "Bài có quá ít chữ để phân tích. Hãy dán thêm phần mô tả của bài.")
    if len(text) > MAX_CHARACTERS:
        raise StudyCareError(
            "invalid_file", f"Bài dài {len(text):,} ký tự, tối đa {MAX_CHARACTERS:,}. Hãy dán phần tóm tắt.")
    return text
