"""Unique point d'appel à l'IA. Aucune autre partie du code n'appelle l'API directement.

- délai max ≈ 20 s, 2 tentatives avec attente (erreurs réseau / surcharge / quota),
- toute panne -> AgentUnavailableError (l'API répond alors 503),
- journal des tokens par appel (SANS contenu des messages ni données personnelles).
"""
from __future__ import annotations

import logging
import os
import threading
import time
import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
except ImportError:
    pass

from .prompts import PROMPT_VERSION

logger = logging.getLogger("app.agent.usage")

TIMEOUT_S = float(os.getenv("AGENT_TIMEOUT_S", "20"))
MAX_ATTEMPTS = 2
RETRY_DELAY_S = float(os.getenv("AGENT_RETRY_DELAY_S", "1.0"))

_ROLE_DEFAULTS = {
    "dialogue": "claude-haiku-5-5",
    "recap": "claude-sonnet-5-5",
    "helper": "claude-haiku-5-5",
}

# Fournisseurs compatibles OpenAI : chaque fournisseur possède sa clé, son URL et son modèle.
_PROVIDER_CONFIG = {
    "gemini": {"key": "GEMINI_API_KEY", "base": "GEMINI_BASE_URL", "default_base": "https://generativelanguage.googleapis.com/v1beta/openai/", "model": "GEMINI_MODEL"},
    "groq": {"key": "GROQ_API_KEY", "base": "GROQ_BASE_URL", "default_base": "https://api.groq.com/openai/v1", "model": "GROQ_MODEL"},
    "openrouter": {"key": "OPENROUTER_API_KEY", "base": "OPENROUTER_BASE_URL", "default_base": "https://openrouter.ai/api/v1", "model": "OPENROUTER_MODEL"},
    "deepseek": {"key": "DEEPSEEK_API_KEY", "base": "DEEPSEEK_BASE_URL", "default_base": "https://api.deepseek.com", "model": "DEEPSEEK_MODEL"},
    "mistral": {"key": "MISTRAL_API_KEY", "base": "MISTRAL_BASE_URL", "default_base": "https://api.mistral.ai/v1", "model": "MISTRAL_MODEL"},
    "openai-compatible": {"key": "LLM_API_KEY", "base": "LLM_BASE_URL", "default_base": "", "model": "LLM_MODEL"},
}


class AgentUnavailableError(Exception):
    """L'IA ne répond pas (clé invalide, réseau, quota, délai dépassé). L'API renvoie 503."""


@dataclass
class LLMResult:
    text: str = ""
    tool_input: dict[str, Any] | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    stop_reason: str | None = None
    provider: str | None = None
    model: str | None = None


@dataclass
class UsageStats:
    """Cumul en mémoire (utile pour evals / estimation de coût)."""
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    latencies_ms: list[float] = field(default_factory=list)
    by_fn: dict[str, dict[str, int]] = field(default_factory=dict)


USAGE = UsageStats()
_usage_lock = threading.Lock()
_backend: Callable[[dict[str, Any]], LLMResult] | None = None  # injectable pour les tests
_client_singleton: Any = None


def _normalize_provider(provider: str) -> str:
    provider = provider.strip().lower()
    return {"claude": "anthropic", "openai": "openai-compatible", "compatible": "openai-compatible"}.get(provider, provider)


def get_provider() -> str:
    """Fournisseur principal choisi dans .env : claude, gemini, groq, etc."""
    return _normalize_provider(os.getenv("LLM_PROVIDER", "gemini"))


def get_model(role: str, provider: str | None = None) -> str:
    """Modèle propre au fournisseur et au rôle (dialogue, recap ou helper)."""
    if role not in _ROLE_DEFAULTS:
        raise ValueError(f"Rôle IA inconnu: {role}")
    provider = _normalize_provider(provider or get_provider())
    prefix = {"anthropic": "CLAUDE", "gemini": "GEMINI", "groq": "GROQ", "openrouter": "OPENROUTER", "deepseek": "DEEPSEEK", "mistral": "MISTRAL"}.get(provider)
    if prefix:
        role_model = os.getenv(f"{prefix}_{role.upper()}_MODEL", "").strip()
        general_model = os.getenv(f"{prefix}_MODEL", "").strip()
        if role_model or general_model:
            return role_model or general_model
    # Compatibilité avec les anciens .env.
    legacy = os.getenv(f"{role.upper()}_MODEL", "").strip()
    if legacy:
        return legacy
    if provider == "anthropic":
        return os.getenv("CLAUDE_MODEL", "").strip() or _ROLE_DEFAULTS[role]
    config = _PROVIDER_CONFIG.get(provider)
    return (os.getenv(config["model"], "").strip() or os.getenv("LLM_MODEL", "").strip()) if config else os.getenv("LLM_MODEL", "").strip()


def set_backend(fn: Callable[[dict[str, Any]], LLMResult] | None) -> None:
    """Remplace l'appel réseau (tests : client simulé). None = retour au vrai client."""
    global _backend
    _backend = fn


def reset_usage() -> None:
    global USAGE
    with _usage_lock:
        USAGE = UsageStats()


def _anthropic_call(req: dict[str, Any]) -> LLMResult:
    global _client_singleton
    import anthropic  # import tardif : les tests n'en ont pas besoin

    if _client_singleton is None:
        key = os.getenv("ANTHROPIC_API_KEY")
        if not key:
            raise AgentUnavailableError("ANTHROPIC_API_KEY manquante")
        _client_singleton = anthropic.Anthropic(api_key=key, timeout=TIMEOUT_S, max_retries=0)
    kwargs: dict[str, Any] = dict(
        model=req["model"], system=req["system"], messages=req["messages"], max_tokens=req["max_tokens"]
    )
    if req.get("tool"):
        kwargs["tools"] = [req["tool"]]
        kwargs["tool_choice"] = {"type": "tool", "name": req["tool"]["name"]}
    resp = _client_singleton.messages.create(**kwargs)
    text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
    tool_input = next((b.input for b in resp.content if getattr(b, "type", "") == "tool_use"), None)
    return LLMResult(
        text=text, tool_input=tool_input,
        input_tokens=getattr(resp.usage, "input_tokens", 0), output_tokens=getattr(resp.usage, "output_tokens", 0),
        stop_reason=getattr(resp, "stop_reason", None),
    )



def _openai_compatible_call(req: dict[str, Any]) -> LLMResult:
    """Appel compatible OpenAI via HTTP standard, sans SDK fournisseur obligatoire."""
    provider = _normalize_provider(req.get("provider") or get_provider())
    config = _PROVIDER_CONFIG.get(provider)
    if not config:
        raise AgentUnavailableError(f"Fournisseur compatible non configuré: {provider}")
    base_url = (os.getenv(config["base"], "").strip() or config["default_base"]).rstrip("/")
    if not base_url:
        raise AgentUnavailableError(f"{config['base']} manquante pour {provider}")
    api_key = os.getenv(config["key"], "").strip()
    if not api_key:
        raise AgentUnavailableError(f"{config['key']} manquante")
    url = base_url if base_url.endswith("/chat/completions") else base_url + "/chat/completions"
    messages = [{"role": "system", "content": req["system"]}, *req["messages"]]
    payload: dict[str, Any] = {
        "model": req["model"], "messages": messages,
        "max_tokens": req["max_tokens"], "temperature": 0.4,
    }
    tool = req.get("tool")
    if tool:
        payload["tools"] = [{"type": "function", "function": {
            "name": tool["name"], "description": tool.get("description", ""),
            "parameters": tool.get("input_schema", {"type": "object", "properties": {}}),
        }}]
        payload["tool_choice"] = {"type": "function", "function": {"name": tool["name"]}}
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError:
        # Conserver le code HTTP pour permettre le retry.
        # Ne jamais journaliser la cl? ni le corps de la r?ponse.
        raise
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("Réponse LLM sans choix")
    choice = choices[0]
    message = choice.get("message") or {}
    content = message.get("content") or ""
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    tool_calls = message.get("tool_calls") or []
    tool_input = None
    if tool_calls:
        raw_args = (tool_calls[0].get("function") or {}).get("arguments", "{}")
        tool_input = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
    usage = data.get("usage") or {}
    return LLMResult(
        text=str(content), tool_input=tool_input,
        input_tokens=int(usage.get("prompt_tokens", 0) or 0),
        output_tokens=int(usage.get("completion_tokens", 0) or 0),
        stop_reason=choice.get("finish_reason"),
    )


def _provider_is_configured(provider: str) -> bool:
    provider = _normalize_provider(provider)

    if provider == "n8n":
        from urllib.parse import urlparse

        url = os.getenv("N8N_WEBHOOK_URL", "").strip()
        parsed = urlparse(url)
        return parsed.scheme == "https" and bool(parsed.netloc)

    if provider == "anthropic":
        return bool(os.getenv("ANTHROPIC_API_KEY", "").strip())

    config = _PROVIDER_CONFIG.get(provider)
    if not config:
        return False

    return bool(
        os.getenv(config["key"], "").strip()
        and (
            os.getenv(config["base"], "").strip()
            or config["default_base"]
        )
        and get_model("dialogue", provider)
    )


def _call_provider(provider: str, req: dict[str, Any]) -> LLMResult:
    provider = _normalize_provider(provider)

    if provider == "n8n":
        from .n8n_client import call_n8n
        return call_n8n(req)

    provider_req = dict(req)
    provider_req["provider"] = provider
    provider_req["model"] = get_model(
        req.get("role", "dialogue"), provider
    )

    if not provider_req["model"]:
        raise AgentUnavailableError(
            f"Modèle manquant pour le fournisseur {provider}"
        )

    if provider == "anthropic":
        return _anthropic_call(provider_req)

    if provider in _PROVIDER_CONFIG:
        return _openai_compatible_call(provider_req)

    raise AgentUnavailableError(
        f"LLM_PROVIDER non supporté: {provider}"
    )

def _configured_call(req: dict[str, Any]) -> LLMResult:
    primary = get_provider()

    fallback_raw = os.getenv(
        "LLM_FALLBACK_PROVIDER", ""
    ).strip()
    fallback = (
        _normalize_provider(fallback_raw)
        if fallback_raw else ""
    )

    # Si le Plan A n'est pas configuré, tenter directement le Plan B.
    if not _provider_is_configured(primary):
        if (
            fallback
            and fallback != primary
            and _provider_is_configured(fallback)
        ):
            logger.warning(
                "Provider principal %s non configuré : fallback %s",
                primary, fallback
            )
            return _call_provider(fallback, req)

        raise AgentUnavailableError(
            f"Configuration ou clé API manquante: {primary}"
        )

    try:
        return _call_provider(primary, req)

    except Exception as primary_error:
        # Ne pas basculer sur une erreur d'authentification 401/403
        # ou une autre erreur non temporaire.
        if not _is_retryable(primary_error):
            raise

        if not fallback or fallback == primary:
            raise

        if not _provider_is_configured(fallback):
            raise AgentUnavailableError(
                f"Fallback non configuré: {fallback}"
            ) from primary_error

        logger.warning(
            "Plan A indisponible (%s) : activation du Plan B %s",
            type(primary_error).__name__, fallback
        )

        try:
            return _call_provider(fallback, req)
        except Exception as fallback_error:
            raise AgentUnavailableError(
                "Les deux fournisseurs IA sont indisponibles."
            ) from fallback_error

def _is_retryable(exc: BaseException) -> bool:
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code >= 500 or exc.code in (408, 429)

    if isinstance(exc, urllib.error.URLError):
        return True

    if isinstance(exc, (TimeoutError, ConnectionError)):
        return True

    name = type(exc).__name__
    if name in {
        "APIConnectionError",
        "APITimeoutError",
        "RateLimitError",
        "InternalServerError",
        "OverloadedError",
    }:
        return True

    status = getattr(exc, "status_code", None)
    return isinstance(status, int) and (
        status >= 500 or status in (408, 429)
    )


def complete(
    *, fn: str, role: str, system: str, messages: list[dict[str, str]],
    max_tokens: int, tool: dict[str, Any] | None = None,
) -> LLMResult:
    """Appel unique à l'IA. Lève AgentUnavailableError en cas de panne."""
    req = {"model": get_model(role), "role": role, "system": system, "messages": messages, "max_tokens": max_tokens, "tool": tool}
    backend = _backend or _configured_call
    last: BaseException | None = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        t0 = time.perf_counter()
        try:
            res = backend(req)
        except AgentUnavailableError:
            raise
        except Exception as exc:  # noqa: BLE001 — toute erreur réseau / quota / clé => indisponible
            last = exc
            status_code = getattr(exc, "code", None)
            if status_code is None:
                status_code = getattr(exc, "status_code", None)

            logger.warning(
                "fn=%s role=%s attempt=%d error=%s http_status=%s",
                fn, role, attempt, type(exc).__name__, status_code,
            )
            if _is_retryable(exc) and attempt < MAX_ATTEMPTS:
                time.sleep(RETRY_DELAY_S)
                continue
            raise AgentUnavailableError(f"IA indisponible ({type(exc).__name__})") from exc
        ms = (time.perf_counter() - t0) * 1000
        _log_usage(fn, role, req["model"], res, ms)
        return res
    raise AgentUnavailableError(f"IA indisponible ({type(last).__name__})")  # pragma: no cover


def _log_usage(fn: str, role: str, model: str, res: LLMResult, ms: float) -> None:
    with _usage_lock:
        USAGE.calls += 1
        USAGE.input_tokens += res.input_tokens
        USAGE.output_tokens += res.output_tokens
        USAGE.latencies_ms.append(ms)
        d = USAGE.by_fn.setdefault(fn, {"calls": 0, "input_tokens": 0, "output_tokens": 0})
        d["calls"] += 1
        d["input_tokens"] += res.input_tokens
        d["output_tokens"] += res.output_tokens
    logger.info(
        "fn=%s role=%s model=%s input_tokens=%d output_tokens=%d latency_ms=%.0f prompt_version=%s",
        fn, role, model, res.input_tokens, res.output_tokens, ms, PROMPT_VERSION,
    )
