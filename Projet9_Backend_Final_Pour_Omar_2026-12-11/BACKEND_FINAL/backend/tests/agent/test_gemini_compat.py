from __future__ import annotations

import json

from app.agent import client


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self): return self.payload


def test_gemini_tool_choice_uses_supported_required_mode(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "not-a-real-key")
    monkeypatch.setenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    captured = {}
    def fake_urlopen(request, timeout):
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        return FakeResponse({"choices": [{"message": {"tool_calls": [{"function": {"arguments": '{"ok":true}'}}]}}]})
    monkeypatch.setattr(client.urllib.request, "urlopen", fake_urlopen)
    req = {
        "provider": "gemini", "model": "gemini-test-model", "role": "recap",
        "system": "Return structured output", "messages": [{"role": "user", "content": "Hi"}],
        "max_tokens": 100, "tool": {
            "name": "submit_recap", "description": "Return recap",
            "input_schema": {"type": "object", "properties": {"ok": {"type": "boolean"}}},
        },
    }
    result = client._openai_compatible_call(req)
    assert captured["payload"]["tool_choice"] == "required"
    assert result.tool_input == {"ok": True}


def test_non_gemini_keeps_named_tool_choice(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "not-a-real-key")
    monkeypatch.setenv("GROQ_MODEL", "groq-test-model")
    captured = {}
    def fake_urlopen(request, timeout):
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        return FakeResponse({"choices": [{"message": {"tool_calls": [{"function": {"arguments": '{"ok":true}'}}]}}]})
    monkeypatch.setattr(client.urllib.request, "urlopen", fake_urlopen)
    req = {
        "provider": "groq", "model": "groq-test-model", "role": "recap",
        "system": "Return structured output", "messages": [{"role": "user", "content": "Hi"}],
        "max_tokens": 100, "tool": {
            "name": "submit_recap", "description": "Return recap",
            "input_schema": {"type": "object", "properties": {"ok": {"type": "boolean"}}},
        },
    }
    client._openai_compatible_call(req)
    assert captured["payload"]["tool_choice"] == {"type": "function", "function": {"name": "submit_recap"}}
