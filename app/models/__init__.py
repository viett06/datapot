"""Mapped tables for StudyCare."""

from app.models.company import Company
from app.models.course_class import CourseClass
from app.models.insight import Insight
from app.models.post import Post, PostVersion
from app.models.praise import Praise
from app.models.project import Project
from app.models.reaction import Reaction
from app.models.review import Review
from app.models.share_link import ShareLink
from app.models.staff_member import StaffMember
from app.models.student import Student

__all__ = [
    "Company",
    "CourseClass",
    "Insight",
    "Post",
    "PostVersion",
    "Praise",
    "Project",
    "Reaction",
    "Review",
    "ShareLink",
    "StaffMember",
    "Student",
]
