"""Tạo đường dẫn đọc được từ tiếng Việt."""

import re
import secrets
import unicodedata


def slugify(value: str, limit: int = 60) -> str:
    folded = unicodedata.normalize("NFD", value.casefold().replace("đ", "d"))
    plain = "".join(char for char in folded if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")[:limit].strip("-")


def paragraphs(body: str) -> list[str]:
    """Các đoạn của bài, cách nhau bằng dòng trống. Giao diện tách theo cùng luật này."""
    return [part.strip() for part in re.split(r"\n\s*\n", body) if part.strip()]


def unique_slug(value: str) -> str:
    return f"{slugify(value) or 'bai'}-{secrets.token_hex(3)}"
