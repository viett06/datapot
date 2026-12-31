import json

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


def json_serializer(value: object) -> str:
    """Store JSON columns as readable UTF-8 instead of \\uXXXX escapes."""
    return json.dumps(value, ensure_ascii=False)


engine = create_engine(settings.SQLALCHEMY_DATABASE_URI, pool_pre_ping=True, json_serializer=json_serializer)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
