"""Chọn nhà cung cấp AI theo cấu hình."""

from functools import lru_cache

from app.core.config import settings
from app.services.ai.ports import LanguageModel


def provider_name() -> str:
    if settings.AI_PROVIDER != "auto":
        return settings.AI_PROVIDER
    if settings.ANTHROPIC_API_KEY is not None:
        return "claude"
    return "openrouter" if settings.OPENROUTER_API_KEY is not None else "offline"


@lru_cache(maxsize=1)
def language_model() -> LanguageModel:
    name = provider_name()
    required = {"claude": settings.ANTHROPIC_API_KEY, "openrouter": settings.OPENROUTER_API_KEY}
    if name in required and required[name] is None:
        raise RuntimeError(f"AI_PROVIDER={name} cần có khóa tương ứng trong .env.")
    # Import theo nhu cầu: bản mẫu không phải tải SDK.
    if name == "claude":
        from app.services.ai.claude import ClaudeModel
        return ClaudeModel()
    if name == "openrouter":
        from app.services.ai.openrouter import OpenRouterModel
        return OpenRouterModel()
    from app.services.ai.offline import OfflineWriter
    return OfflineWriter()
