from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, StringConstraints

from app.schema.common import Command, PraiseView


class StoryCard(BaseModel):
    slug: str
    title: str
    excerpt: str
    student_name: str
    student_slug: str
    course_name: str
    progress_before: str
    progress_after: str
    impact: str
    published_at: datetime
    saves: int


class Story(StoryCard):
    body: str
    praise: PraiseView | None


class StoryList(BaseModel):
    company_name: str | None = None
    stories: list[StoryCard]


class Profile(BaseModel):
    name: str
    stories: list[StoryCard]
    praises: list[PraiseView]


class Visitor(Command):
    visitor_id: UUID


class ThanksRequest(Visitor):
    sender_name: Annotated[str, StringConstraints(strip_whitespace=True, max_length=80)] = ""
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=280)]


class SaveCount(BaseModel):
    saves: int


class Metric(BaseModel):
    key: str
    value: float | None
    target: float
    sample: int


class Metrics(BaseModel):
    metrics: list[Metric]


class Status(BaseModel):
    ai: str
    ai_source: str
    demo: bool
