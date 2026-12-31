"""Năng lực AI mà StudyCare cần, và dạng kết quả mà mọi nhà cung cấp phải trả về."""

from typing import Literal, Protocol, TypeVar

from pydantic import BaseModel

Channel = Literal["web", "linkedin", "facebook", "internal", "teams", "email"]
Result = TypeVar("Result", bound=BaseModel)


class Strength(BaseModel):
    text: str
    evidence: str


class InsightDraft(BaseModel):
    progress_before: str
    progress_after: str
    strengths: list[Strength]
    impact: str
    impact_evidence: str
    sensitive_terms: list[str]


class PostText(BaseModel):
    title: str
    body: str


class ChannelPost(PostText):
    channel: Channel


class PostDrafts(BaseModel):
    posts: list[ChannelPost]


class LanguageModel(Protocol):
    source: str

    def generate(self, instruction: str, data: dict[str, object], schema: type[Result]) -> Result: ...
