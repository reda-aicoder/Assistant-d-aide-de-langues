from __future__ import annotations

import io
import json
import urllib.error

import pytest

from app.agent import client, n8n_client


class FakeResponse:
    def __init__(self, payload: dict):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def base_req(tool=None):
    return {
        "role": "dialogue",
        "system": "Réponds simplement à l'apprenant.",
        "messages": [{"role": "user", "content": "Bonjour"}],
        "max_tokens": 200,
        "tool": tool,
    }


def test_plain_text_webhook_response(monkeypatch):
    monkeypatch.setenv("N8N_WEBHOOK_URL", "https://mock.example/webhook/llm")
    captured = {}

    def fake_urlopen(request, timeout):
        captured["body"] = json.loads(request.data.decode("utf-8"))
        captured["timeout"] = timeout
        return FakeResponse({"provider": "openai", "model": "mock-model", "content": "Bonjour !"})

    monkeypatch.setattr(n8n_client.urllib.request, "urlopen", fake_urlopen)
    result = n8n_client.call_n8n(base_req())

    assert result.text == "Bonjour !"
    assert result.tool_input is None
    assert result.provider == "n8n"
    assert result.model == "mock-model"
    assert "Bonjour" in captured["body"]["prompt"]


def test_tool_response_is_parsed_as_json(monkeypatch):
    monkeypatch.setenv("N8N_WEBHOOK_URL", "https://mock.example/webhook/llm")
    tool = {
        "name": "submit_suggestions",
        "description": "Return exactly three suggestions",
        "input_schema": {"type": "object", "properties": {"suggestions": {"type": "array"}}},
    }
    monkeypatch.setattr(
        n8n_client.urllib.request,
        "urlopen",
        lambda request, timeout: FakeResponse({
            "provider": "openai",
            "model": "mock-model",
            "content": '{"suggestions":["A","B","C"]}',
        }),
    )

    result = n8n_client.call_n8n(base_req(tool))
    assert result.text == ""
    assert result.tool_input == {"suggestions": ["A", "B", "C"]}


def test_tool_response_accepts_json_fence_but_not_invalid_json():
    text, data = n8n_client._parse_content('```json\n{"ok":true}\n```', True)
    assert text == ""
    assert data == {"ok": True}
    with pytest.raises(ValueError, match="valid JSON"):
        n8n_client._parse_content("not json", True)


def test_auth_header_is_added_only_when_configured(monkeypatch):
    monkeypatch.setenv("N8N_WEBHOOK_URL", "https://mock.example/webhook/llm")
    monkeypatch.setenv("N8N_AUTH_HEADER_NAME", "X-Workflow-Token")
    monkeypatch.setenv("N8N_AUTH_HEADER_VALUE", "test-secret")
    captured = {}

    def fake_urlopen(request, timeout):
        captured["header"] = request.get_header("X-workflow-token")
        return FakeResponse({"content": "ok"})

    monkeypatch.setattr(n8n_client.urllib.request, "urlopen", fake_urlopen)
    n8n_client.call_n8n(base_req())
    assert captured["header"] == "test-secret"


def test_fallback_is_only_for_retryable_errors(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "n8n")
    monkeypatch.setenv("LLM_FALLBACK_PROVIDER", "gemini")
    monkeypatch.setattr(client, "_provider_is_configured", lambda provider: True)
    calls = []

    def fake_call(provider, req):
        calls.append(provider)
        if provider == "n8n":
            raise urllib.error.HTTPError("https://mock", 429, "quota", {}, io.BytesIO())
        return client.LLMResult(text="gemini fallback")

    monkeypatch.setattr(client, "_call_provider", fake_call)
    result = client._configured_call({"role": "dialogue"})
    assert result.text == "gemini fallback"
    assert calls == ["n8n", "gemini"]

    calls.clear()

    def forbidden_call(provider, req):
        calls.append(provider)
        raise urllib.error.HTTPError("https://mock", 403, "forbidden", {}, io.BytesIO())

    monkeypatch.setattr(client, "_call_provider", forbidden_call)
    with pytest.raises(urllib.error.HTTPError):
        client._configured_call({"role": "dialogue"})
    assert calls == ["n8n"]
