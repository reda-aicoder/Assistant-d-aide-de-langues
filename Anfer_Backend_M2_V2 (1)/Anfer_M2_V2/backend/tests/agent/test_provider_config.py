"""Tests de sélection des fournisseurs configurés dans .env."""

from app.agent import client


def test_provider_alias_claude(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "claude")
    assert client.get_provider() == "anthropic"


def test_model_is_selected_per_provider(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "claude")
    monkeypatch.setenv("CLAUDE_MODEL", "claude-model-test")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-model-test")
    assert client.get_model("dialogue") == "claude-model-test"
    assert client.get_model("dialogue", "gemini") == "gemini-model-test"


def test_role_specific_model_overrides_provider_default(monkeypatch):
    monkeypatch.setenv("GEMINI_MODEL", "gemini-default")
    monkeypatch.setenv("GEMINI_RECAP_MODEL", "gemini-recap-special")
    assert client.get_model("dialogue", "gemini") == "gemini-default"
    assert client.get_model("recap", "gemini") == "gemini-recap-special"


def test_missing_primary_key_uses_configured_fallback(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "claude")
    monkeypatch.setenv("LLM_FALLBACK_PROVIDER", "gemini")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "fake-gemini-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")

    calls = []

    def fake_call(provider, req):
        calls.append(provider)
        return client.LLMResult(text="ok")

    monkeypatch.setattr(client, "_call_provider", fake_call)
    result = client._configured_call({"role": "dialogue"})
    assert result.text == "ok"
    assert calls == ["gemini"]
