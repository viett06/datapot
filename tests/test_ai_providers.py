"""Các bộ nối AI: kiểm tra yêu cầu gửi đi và cách xử lý lỗi, không gọi mạng thật."""

import json
from unittest.mock import patch

import anthropic
import httpx2
import pytest
from pydantic import SecretStr

from app.core.config import settings
from app.core.errors import StudyCareError
from app.services.ai.claude import ClaudeModel
from app.services.ai.openrouter import OpenRouterModel, strict_schema
from app.services.ai.ports import PostDrafts, PostText


def claude(handler):
    http = anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler))
    return ClaudeModel(anthropic.Anthropic(api_key="test", base_url="http://claude.test", max_retries=0, http_client=http))


def message(text, stop_reason="end_turn"):
    return httpx2.Response(200, json={
        "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-opus-5-6",
        "content": [{"type": "text", "text": text}], "stop_reason": stop_reason, "stop_sequence": None,
        "usage": {"input_tokens": 1, "output_tokens": 1}})


def test_claude_request_carries_schema_effort_and_fallback():
    seen = {}

    def handler(request):
        seen.update(json.loads(request.content), beta=request.headers["anthropic-beta"])
        return message('{"title": "Tiêu đề", "body": "Nội dung"}')

    result = claude(handler).generate("Chỉ dẫn", {"body": "bài"}, PostText)
    assert result == PostText(title="Tiêu đề", body="Nội dung")
    assert seen["model"] == settings.CLAUDE_MODEL and seen["system"] == "Chỉ dẫn"
    assert seen["output_config"]["effort"] == settings.AI_EFFORT
    assert seen["output_config"]["format"]["type"] == "json_schema"
    assert seen["fallbacks"] == "default" and "server-side-fallback-2026-07-01" in seen["beta"]
    assert json.loads(seen["messages"][0]["content"]) == {"body": "bài"}


@pytest.mark.parametrize("response", [
    lambda _: httpx2.Response(401, json={"type": "error", "error": {"type": "authentication_error", "message": "x"}}),
    lambda _: httpx2.Response(429, json={"type": "error", "error": {"type": "rate_limit_error", "message": "x"}}),
    lambda _: httpx2.Response(500, json={"type": "error", "error": {"type": "api_error", "message": "x"}}),
    lambda _: message('{"title": "thiếu', "max_tokens"),
    lambda _: message("", "refusal"),
])
def test_claude_failures_become_one_friendly_error(response):
    with pytest.raises(StudyCareError) as error:
        claude(response).generate("Chỉ dẫn", {}, PostText)
    assert error.value.code == "ai_unavailable"


def test_openrouter_uses_strict_schema_and_hides_upstream_errors():
    from io import BytesIO
    reply = json.dumps({"choices": [{"message": {"content": '{"title": "T", "body": "B"}'}}]}).encode()
    with patch.object(settings, "OPENROUTER_API_KEY", SecretStr("test")):
        with patch("app.services.ai.openrouter.urlopen", return_value=BytesIO(reply)) as call:
            assert OpenRouterModel().generate("Chỉ dẫn", {"a": 1}, PostText).title == "T"
            sent = json.loads(call.call_args.args[0].data)
            assert sent["response_format"]["json_schema"]["schema"]["additionalProperties"] is False
        with patch("app.services.ai.openrouter.urlopen", side_effect=TimeoutError):
            with pytest.raises(StudyCareError):
                OpenRouterModel().generate("Chỉ dẫn", {}, PostText)


def test_nested_objects_are_closed_for_strict_mode():
    schema = strict_schema(PostDrafts)
    assert schema["additionalProperties"] is False
    assert schema["$defs"]["ChannelPost"]["additionalProperties"] is False
