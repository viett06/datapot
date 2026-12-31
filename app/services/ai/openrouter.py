"""OpenRouter JSON adapter. No database access or publishing policy here."""

import json
import logging
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pydantic import ValidationError

from app.core.config import settings
from app.core.errors import StudyCareError
from app.services.ai.ports import Result

URL = "https://openrouter.ai/api/v1/chat/completions"
logger = logging.getLogger(__name__)


class OpenRouterModel:
    def __init__(self):
        self.source = settings.OPENROUTER_MODEL

    def generate(self, instruction: str, data: dict[str, object], schema: type[Result]) -> Result:
        body = {
            "model": settings.OPENROUTER_MODEL,
            "provider": {"require_parameters": True},
            "messages": [
                {"role": "system", "content": instruction},
                {"role": "user", "content": json.dumps(data, ensure_ascii=False)},
            ],
            "response_format": {"type": "json_schema", "json_schema": {
                "name": schema.__name__, "strict": True, "schema": strict_schema(schema)}},
        }
        request = Request(URL, data=json.dumps(body, ensure_ascii=False).encode(), headers={
            "Authorization": "Bearer " + settings.OPENROUTER_API_KEY.get_secret_value(),
            "Content-Type": "application/json",
        })
        try:
            with urlopen(request, timeout=settings.AI_TIMEOUT_SECONDS) as response:
                result = json.load(response)
        except HTTPError as error:
            logger.warning("OpenRouter returned HTTP %s", error.code)
            error.close()
            raise StudyCareError("ai_unavailable", "AI chưa xử lý được yêu cầu này. Bạn thử lại nhé.") from None
        except (URLError, OSError, ValueError) as error:
            logger.warning("OpenRouter request failed (%s)", type(error).__name__)
            raise StudyCareError("ai_unavailable", "Chưa kết nối được AI. Bạn thử lại nhé.") from None
        try:
            return schema.model_validate_json(result["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError, ValidationError):
            raise StudyCareError("ai_unavailable", "AI trả kết quả chưa hợp lệ. Bạn thử lại nhé.") from None


def strict_schema(schema: type[Result]) -> dict[str, object]:
    """Strict mode đòi mọi object phải khai báo additionalProperties = false."""
    def close(node: object) -> object:
        if isinstance(node, dict):
            node = {key: close(value) for key, value in node.items()}
            if node.get("type") == "object":
                node["additionalProperties"] = False
        elif isinstance(node, list):
            node = [close(item) for item in node]
        return node

    return close(schema.model_json_schema())
