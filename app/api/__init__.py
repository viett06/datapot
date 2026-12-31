"""Register the versioned HTTP API routes."""

from fastapi import APIRouter, Depends, Response

from app.api import classes, company, reviews, session, share, stories
from app.core.config import settings


def no_store(response: Response) -> None:
    response.headers["Cache-Control"] = "no-store"


api_router = APIRouter(prefix=settings.API_V1_PREFIX, dependencies=[Depends(no_store)])
for module in (session, classes, company, share, reviews, stories):
    api_router.include_router(module.router)
