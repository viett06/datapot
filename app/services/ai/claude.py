"""Claude qua SDK chính thức. Không ghi nội dung bài vào log hay thông báo lỗi."""

import json
import logging

import anthropic
from pydantic import ValidationError

from app.core.config import settings
from app.core.errors import StudyCareError
from app.services.ai.ports import Result

logger = logging.getLogger(__name__)


class ClaudeModel:
    def __init__(self, client: anthropic.Anthropic | None = None):
        self.source = settings.CLAUDE_MODEL
        self._client = client or anthropic.Anthropic(
            api_key=settings.ANTHROPIC_API_KEY.get_secret_value(),
            timeout=settings.AI_TIMEOUT_SECONDS, max_retries=1,
        )

    def generate(self, instruction: str, data: dict[str, object], schema: type[Result]) -> Result:
        try:
            response = self._client.beta.messages.parse(
                model=settings.CLAUDE_MODEL,
                max_tokens=16_000,
                system=instruction,
                messages=[{"role": "user", "content": json.dumps(data, ensure_ascii=False)}],
                output_config={"effort": settings.AI_EFFORT},
                output_format=schema,
                # Bộ lọc an toàn từ chối nhầm thì API tự chuyển sang model dự phòng phù hợp.
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
        except (anthropic.AuthenticationError, anthropic.PermissionDeniedError) as error:
            logger.error("Claude rejected the credentials (HTTP %s)", error.status_code)
            raise StudyCareError("ai_unavailable", "Khóa Claude chưa đúng hoặc chưa có quyền.") from None
        except (anthropic.RateLimitError, anthropic.OverloadedError) as error:
            logger.warning("Claude is busy (HTTP %s)", error.status_code)
            raise StudyCareError("ai_unavailable", "AI đang quá tải. Bạn thử lại sau ít phút.") from None
        except anthropic.APIStatusError as error:
            logger.error("Claude returned HTTP %s (request %s)", error.status_code, error.request_id)
            raise StudyCareError("ai_unavailable", "AI chưa xử lý được yêu cầu này. Bạn thử lại nhé.") from None
        except anthropic.APIConnectionError as error:
            logger.warning("Claude connection failed (%s)", type(error).__name__)
            raise StudyCareError("ai_unavailable", "Chưa kết nối được AI. Bạn thử lại nhé.") from None
        except (ValidationError, ValueError):
            raise StudyCareError("ai_unavailable", "AI trả kết quả chưa hợp lệ. Bạn thử lại nhé.") from None

        if response.stop_reason != "end_turn" or response.parsed_output is None:
            logger.warning("Claude stopped with %s", response.stop_reason)
            raise StudyCareError("ai_unavailable", "AI chưa viết xong bài này. Bạn thử lại nhé.")
        return response.parsed_output
