"""Application configuration and typed environment settings."""

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL, make_url

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    DB_USER: str
    DB_PASSWORD: SecretStr
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DATABASE_URL: SecretStr | None = None

    PROJECT_NAME: str = "StudyCare"
    API_V1_PREFIX: str = "/api/v1"
    # Ký phiên đăng nhập của nhân sự; đổi khóa thì mọi phiên đang mở hết hiệu lực.
    SECRET_KEY: SecretStr = Field(min_length=32)
    SESSION_HOURS: int = Field(default=12, ge=1, le=168)
    # Cho phép vào nhanh bằng tài khoản mẫu ở trang đăng nhập. Chỉ bật khi trình diễn.
    DEMO_MODE: bool = False
    # Link của học viên sống thêm ngần này ngày kể từ lần mở gần nhất.
    SHARE_LINK_DAYS: int = Field(default=60, ge=1, le=365)

    # auto: có khóa Claude thì dùng Claude, không thì OpenRouter, không có khóa nào thì bản mẫu offline.
    AI_PROVIDER: Literal["auto", "claude", "openrouter", "offline"] = "auto"
    AI_TIMEOUT_SECONDS: float = Field(default=90, ge=5, le=300)
    ANTHROPIC_API_KEY: SecretStr | None = None
    CLAUDE_MODEL: str = "claude-opus-5-6"
    AI_EFFORT: Literal["low", "medium", "high"] = "medium"
    OPENROUTER_API_KEY: SecretStr | None = None
    OPENROUTER_MODEL: str = "openai/gpt-4.1-mini"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> URL:
        if self.DATABASE_URL is not None:
            return make_url(self.DATABASE_URL.get_secret_value())

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.DB_USER,
            password=self.DB_PASSWORD.get_secret_value(),
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        )


settings = Settings()
