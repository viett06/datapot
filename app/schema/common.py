"""Kiểu dữ liệu dùng chung cho yêu cầu gửi lên."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Sentence = Annotated[str, StringConstraints(strip_whitespace=True, min_length=5, max_length=300)]
OptionalText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=600)]
Term = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
Email = Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]
ShareLevel = Literal["blocked", "internal", "public_review", "public"]


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FindingView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    kind: str
    text: str
    message: str
    can_confirm: bool


class StrengthView(BaseModel):
    text: str
    evidence: str


class PraiseView(BaseModel):
    text: str
    lecturer: str


class VersionView(BaseModel):
    channel: str
    title: str
    body: str
