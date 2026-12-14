from __future__ import annotations

import io
import json
import urllib.error

import pytest

from app.agent import client, n8n_client


class FakeResponse:
    def __init__(self, payload: object):
        self.payload = json.dumps(payload, ensure_ascii=False).encode("utf-8")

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
        return FakeResponse({
            "provider": "groq:openai/gpt-oss-120b",
            "model": "openai/gpt-oss-120b",
            "content": "Bonjour !",
        })

    monkeypatch.setattr(n8n_client.urllib.request, "urlopen", fake_urlopen)
    result = n8n_client.call_n8n(base_req())

    assert result.text == "Bonjour !"
    assert result.tool_input is None
    assert result.provider == "n8n"
    assert result.upstream_provider == "groq:openai/gpt-oss-120b"
    assert result.model == "openai/gpt-oss-120b"
    assert "Bonjour" in captured["body"]["prompt"]
    assert captured["timeout"] == float(client.TIMEOUT_S)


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
    data = n8n_client._parse_tool_content('```json\n{"ok":true}\n```')
    assert data == {"ok": True}
    with pytest.raises(n8n_client.N8NWebhookError) as exc:
        n8n_client._parse_tool_content("not json")
    assert exc.value.status_code == 502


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


def test_auth_header_pair_must_be_complete(monkeypatch):
    monkeypatch.setenv("N8N_WEBHOOK_URL", "https://mock.example/webhook/llm")
    monkeypatch.setenv("N8N_AUTH_HEADER_NAME", "X-Workflow-Token")
    monkeypatch.delenv("N8N_AUTH_HEADER_VALUE", raising=False)
    with pytest.raises(n8n_client.N8NWebhookError):
        n8n_client.call_n8n(base_req())


def test_http_error_envelope_quota_is_mapped_to_429():
    with pytest.raises(n8n_client.N8NWebhookError) as exc:
        n8n_client._raise_for_workflow_error({
            "ok": False,
            "error": {"code": "QUOTA_EXCEEDED", "message": "quota reached"},
        })
    assert exc.value.status_code == 429
    assert client._is_retryable(exc.value)


def test_http_error_envelope_forbidden_is_not_retryable():
    with pytest.raises(n8n_client.N8NWebhookError) as exc:
        n8n_client._raise_for_workflow_error({
            "ok": False,
            "error": {"code": "FORBIDDEN", "message": "not allowed"},
        })
    assert exc.value.status_code == 403
    assert not client._is_retryable(exc.value)


def test_fallback_is_only_for_retryable_errors(monkeypatch):
    client.reset_usage()
    monkeypatch.setenv("LLM_PROVIDER", "n8n")
    monkeypatch.setenv("LLM_FALLBACK_PROVIDER", "gemini")
    monkeypatch.setattr(client, "_provider_is_configured", lambda provider: True)
    monkeypatch.setattr(client, "RETRY_DELAY_S", 0)
    calls = []

    def fake_call(provider, req):
        calls.append(provider)
        if provider == "n8n":
            raise urllib.error.HTTPError("https://mock", 429, "quota", {}, io.BytesIO())
        return client.LLMResult(text="gemini fallback", provider="gemini", model="gemini-test")

    monkeypatch.setattr(client, "_call_provider", fake_call)
    result = client._configured_call({"role": "dialogue"})
    assert result.text == "gemini fallback"
    assert calls == ["n8n", "n8n", "gemini"]
    assert client.USAGE.primary_failures == 1
    assert client.USAGE.fallback_attempts == 1
    assert client.USAGE.fallback_successes == 1
    assert client.USAGE.fallback_failures == 0

    calls.clear()
    client.reset_usage()

    def forbidden_call(provider, req):
        calls.append(provider)
        raise urllib.error.HTTPError("https://mock", 403, "forbidden", {}, io.BytesIO())

    monkeypatch.setattr(client, "_call_provider", forbidden_call)
    with pytest.raises(urllib.error.HTTPError):
        client._configured_call({"role": "dialogue"})
    assert calls == ["n8n"]
    assert client.USAGE.fallback_attempts == 0


def test_transient_gemini_fallback_503_is_retried_once(monkeypatch):
    client.reset_usage()
    monkeypatch.setenv("LLM_PROVIDER", "n8n")
    monkeypatch.setenv("LLM_FALLBACK_PROVIDER", "gemini")
    monkeypatch.setattr(client, "_provider_is_configured", lambda provider: True)
    monkeypatch.setattr(client, "RETRY_DELAY_S", 0)
    calls = []

    def fake_call(provider, req):
        calls.append(provider)
        if provider == "n8n":
            raise urllib.error.URLError("temporary TLS failure")
        if calls.count("gemini") == 1:
            raise urllib.error.HTTPError(
                "https://gemini.mock", 503, "Service Unavailable", {},
                io.BytesIO(b'{"error":{"status":"UNAVAILABLE","message":"temporary overload"}}'),
            )
        return client.LLMResult(text="Gemini recovered", provider="gemini", model="gemini-test")

    monkeypatch.setattr(client, "_call_provider", fake_call)
    result = client._configured_call({"role": "dialogue"})
    assert result.text == "Gemini recovered"
    assert calls == ["n8n", "n8n", "gemini", "gemini"]
    assert client.USAGE.fallback_attempts == 1
    assert client.USAGE.fallback_successes == 1
    assert client.USAGE.fallback_failures == 0


def test_missing_n8n_webhook_uses_configured_gemini_fallback(monkeypatch):
    client.reset_usage()
    monkeypatch.setenv("LLM_PROVIDER", "n8n")
    monkeypatch.setenv("LLM_FALLBACK_PROVIDER", "gemini")
    monkeypatch.delenv("N8N_WEBHOOK_URL", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "fake-gemini-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")
    calls = []

    monkeypatch.setattr(client, "_call_provider", lambda provider, req: calls.append(provider) or client.LLMResult(text="fallback"))
    monkeypatch.setattr(client, "_provider_is_configured", lambda provider: provider == "gemini")

    result = client._configured_call({"role": "dialogue"})
    assert result.text == "fallback"
    assert calls == ["gemini"]
    assert client.USAGE.fallback_attempts == 1
    assert client.USAGE.fallback_successes == 1


def test_provider_configuration_and_model_label(monkeypatch):
    monkeypatch.setenv("N8N_WEBHOOK_URL", "https://mock.example/webhook/llm")
    monkeypatch.setenv("N8N_MODEL_LABEL", "workflow-model")
    assert client._provider_is_configured("n8n")
    assert client.get_model("helper", "n8n") == "workflow-model"


def test_n8n_provider_is_selected_and_dispatched(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "n8n")
    monkeypatch.setenv("N8N_WEBHOOK_URL", "https://mock.example/webhook/llm")
    monkeypatch.setattr(n8n_client.urllib.request, "urlopen", lambda request, timeout: FakeResponse({"model": "mock-model", "content": "Hi"}))
    result = client._call_provider("n8n", base_req())
    assert result.text == "Hi"
    assert result.provider == "n8n"
    assert result.model == "mock-model"


def test_usage_logs_actual_provider_and_model(monkeypatch, caplog):
    client.reset_usage()
    result = client.LLMResult(
        text="ok", input_tokens=12, output_tokens=5,
        provider="n8n", model="mock-model", upstream_provider="groq",
    )
    client._log_usage("smoke", "helper", "mock-model", result, 12.0)
    assert client.USAGE.by_provider["n8n"]["calls"] == 1
    assert "provider=n8n" in caplog.text or client.USAGE.by_provider["n8n"]["calls"] == 1


def test_four_agent_functions_route_through_n8n(monkeypatch, scenario_fr, history):
    """Test de bout en bout simulé : les 4 fonctions utilisent le même adaptateur n8n."""
    from app.agent.engine import generate_reply
    from app.agent.helpers import suggest_replies, translate_word
    from app.agent.recap import generate_recap
    from app.agent.schemas import Turn

    monkeypatch.setenv("LLM_PROVIDER", "n8n")
    monkeypatch.setenv("LLM_FALLBACK_PROVIDER", "")
    monkeypatch.setenv("N8N_WEBHOOK_URL", "https://mock.example/webhook/llm")
    monkeypatch.setenv("N8N_TIMEOUT_S", "3")

    recap_payload = {
        "summary": "Tu as commandé un café.",
        "encouragement": "Continue ainsi !",
        "strengths": ["Tu as participé à la conversation."],
        "tips": ["Travaille la conjugaison de prendre."],
        "errors": [{
            "type": "grammar",
            "category": "G_CONJ",
            "original": "je prendre un café",
            "correction": "je prends un café",
            "explanation": "Avec je, prendre se conjugue prends.",
        }],
    }
    queued = [
        {"provider": "groq", "model": "gpt-oss-120b", "content": "Très bien. Quel plat souhaitez-vous ?"},
        {"provider": "groq", "model": "gpt-oss-120b", "content": '{"suggestions":["Je voudrais une soupe.","Je prends un café.","L\'addition, s\'il vous plaît."]}'},
        {"provider": "groq", "model": "gpt-oss-120b", "content": "quickly"},
        {"provider": "groq", "model": "gpt-oss-120b", "content": json.dumps(recap_payload, ensure_ascii=False)},
    ]
    seen_requests = []

    def fake_urlopen(request, timeout):
        seen_requests.append(json.loads(request.data.decode("utf-8")))
        return FakeResponse(queued.pop(0))

    monkeypatch.setattr(n8n_client.urllib.request, "urlopen", fake_urlopen)

    reply = generate_reply(scenario_fr, "A1", history, "Je voudrais un café")
    assert reply.text

    suggestions = suggest_replies(scenario_fr, "A1", history)
    assert len(suggestions) == 3

    translation = translate_word("rapidement", "fr", "en", context="Je marche rapidement dans la rue.")
    assert translation == "quickly"

    recap_history = history + [Turn(role="student", text="je prendre un café")]
    recap = generate_recap(scenario_fr, "A1", recap_history)
    assert recap.summary == "Tu as commandé un café."
    assert len(recap.errors) == 1

    assert len(seen_requests) == 4
    assert all(set(body.keys()) == {"prompt"} for body in seen_requests)
