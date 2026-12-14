import pytest

from app.agent import client, costs


def test_n8n_requires_upstream_price_not_gemini_price(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "n8n")
    monkeypatch.setenv("PRICE_RECAP_IN", "0.30")
    monkeypatch.delenv("N8N_PRICE_RECAP_IN", raising=False)
    with pytest.raises(RuntimeError, match="Coût n8n non estimable"):
        costs._price("recap", "in")


def test_gemini_direct_uses_gemini_price_variables(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("PRICE_RECAP_IN", "0.30")
    monkeypatch.setenv("N8N_PRICE_RECAP_IN", "9.99")
    assert costs._price("recap", "in") == 0.30


def test_n8n_usage_without_token_metadata_cannot_be_used_for_costs(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "n8n")
    client.reset_usage()
    with pytest.raises(RuntimeError, match="Coût n8n non estimable"):
        costs.avg_from_usage()


def test_n8n_session_cost_does_not_reuse_gemini_default_averages(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "n8n")
    client.reset_usage()
    monkeypatch.setenv("N8N_PRICE_DIALOGUE_IN", "0.1")
    monkeypatch.setenv("N8N_PRICE_DIALOGUE_OUT", "0.2")
    monkeypatch.setenv("N8N_PRICE_HELPER_IN", "0.1")
    monkeypatch.setenv("N8N_PRICE_HELPER_OUT", "0.2")
    monkeypatch.setenv("N8N_PRICE_RECAP_IN", "0.1")
    monkeypatch.setenv("N8N_PRICE_RECAP_OUT", "0.2")
    with pytest.raises(RuntimeError, match="Coût n8n non estimable"):
        costs.estimate_session_cost()
