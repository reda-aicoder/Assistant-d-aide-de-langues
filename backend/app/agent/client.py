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
import ssl
from dataclasses import dataclass, field
from typing import Any, Callable
from pathlib import Path

try:
    from dotenv import load_dotenv
    # client.py vit sous backend/app/agent ; parents[1] correspond à backend/.
    # Charger d'abord backend/.env (sans écraser les variables déjà exportées).
    backend_env = Path(__file__).resolve().parents[1] / ".env"
    root_env = backend_env.parent.parent / ".env"
    if backend_env.is_file():
        load_dotenv(backend_env, override=False)
    elif root_env.is_file():
        load_dotenv(root_env, override=False)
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
    upstream_provider: str | None = None


@dataclass
class UsageStats:
    """Cumul en mémoire (utile pour evals / estimation de coût)."""
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    latencies_ms: list[float] = field(default_factory=list)
    by_fn: dict[str, dict[str, int]] = field(default_factory=dict)
    by_provider: dict[str, dict[str, int]] = field(default_factory=dict)
    # Suivi explicite du basculement n8n -> Gemini, sans journaliser de secrets.
    primary_failures: int = 0
    fallback_attempts: int = 0
    fallback_successes: int = 0
    fallback_failures: int = 0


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
    if provider == "n8n":
        return os.getenv("N8N_MODEL_LABEL", "n8n-workflow").strip() or "n8n-workflow"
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
        # Gemini's OpenAI-compatible Chat Completions endpoint documents
        # string modes (none/auto/required/validated), not OpenAI's named-tool
        # descriptor object. There is only one declared function here, so
        # `required` forces that single function without sending an unsupported shape.
        if provider == "gemini":
            payload["tool_choice"] = "required"
        else:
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
        if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
            return False
        header_name = os.getenv("N8N_AUTH_HEADER_NAME", "").strip()
        header_value = os.getenv("N8N_AUTH_HEADER_VALUE", "").strip()
        return bool(header_name) == bool(header_value)
    if provider == "anthropic":
        return bool(os.getenv("ANTHROPIC_API_KEY", "").strip())
    config = _PROVIDER_CONFIG.get(provider)
    if not config:
        return False
    return bool(
        os.getenv(config["key"], "").strip()
        and (os.getenv(config["base"], "").strip() or config["default_base"])
        and get_model("dialogue", provider)
    )


def _call_provider(provider: str, req: dict[str, Any]) -> LLMResult:
    """Appelle un fournisseur et conserve l'identité du fournisseur réellement utilisé."""
    provider = _normalize_provider(provider)
    if provider == "n8n":
        from .n8n_client import call_n8n
        result = call_n8n(req)
        result.provider = "n8n"
        result.model = result.model or get_model(req.get("role", "dialogue"), "n8n")
        return result

    provider_req = dict(req)
    provider_req["provider"] = provider
    provider_req["model"] = get_model(req.get("role", "dialogue"), provider)
    if not provider_req["model"]:
        raise AgentUnavailableError(f"Modèle manquant pour le fournisseur {provider}")
    if provider == "anthropic":
        result = _anthropic_call(provider_req)
    elif provider in _PROVIDER_CONFIG:
        result = _openai_compatible_call(provider_req)
    else:
        raise AgentUnavailableError(f"LLM_PROVIDER non supporté: {provider}")
    result.provider = provider
    result.model = provider_req["model"]
    return result


def _safe_error_diagnostics(exc: BaseException) -> str:
    """Return useful provider diagnostics without logging request bodies or credentials."""
    status = getattr(exc, "code", None)
    if not isinstance(status, int):
        status = getattr(exc, "status_code", None)
    provider_code = getattr(exc, "code", None)
    if isinstance(exc, urllib.error.HTTPError):
        reason = str(getattr(exc, "reason", ""))[:80]
        detail = ""
        # Provider errors are JSON in most cases. Extract only the short error
        # status/code/message; never log request payloads, headers or API keys.
        try:
            raw = exc.read(4096).decode("utf-8", errors="replace")
            payload = json.loads(raw) if raw else {}
            error = payload.get("error", payload) if isinstance(payload, dict) else {}
            if isinstance(error, dict):
                err_code = str(error.get("status") or error.get("code") or "")[:60]
                message = str(error.get("message") or "")[:180]
                parts = [part for part in (f"provider_code={err_code}" if err_code else "", f"message={message}" if message else "") if part]
                if parts:
                    detail = " " + " ".join(parts)
        except Exception:
            pass
        retry_after = ""
        try:
            value = exc.headers.get("Retry-After") if exc.headers else None
            if value:
                retry_after = f" retry_after={str(value)[:30]}s"
        except Exception:
            pass
        return f"type={type(exc).__name__} http_status={status} reason={reason}{retry_after}{detail}"
    if isinstance(exc, ssl.SSLError):
        # SSL exception text contains the TLS alert, not the webhook URL or credentials.
        reason = str(exc)[:140]
        return f"type={type(exc).__name__} reason={reason}"
    if status is not None or provider_code is not None:
        return f"type={type(exc).__name__} status={status} code={provider_code}"
    return f"type={type(exc).__name__}"


def _retry_delay(exc: BaseException, attempt: int) -> float:
    """Use Retry-After where available, otherwise bounded exponential backoff."""
    if isinstance(exc, urllib.error.HTTPError) and exc.headers:
        raw = exc.headers.get("Retry-After")
        if raw:
            try:
                return min(max(float(raw), 0.0), 30.0)
            except (TypeError, ValueError):
                pass
    return min(max(RETRY_DELAY_S, 0.0) * (2 ** (attempt - 1)), 30.0)


def _call_provider_with_retry(provider: str, req: dict[str, Any]) -> LLMResult:
    """Retry transient provider/network failures once before switching provider."""
    last_error: BaseException | None = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return _call_provider(provider, req)
        except Exception as exc:
            last_error = exc
            if not _is_retryable(exc) or attempt >= MAX_ATTEMPTS:
                raise
            delay = _retry_delay(exc, attempt)
            logger.warning(
                "Provider %s temporairement indisponible (%s) ; nouvelle tentative %d/%d dans %.1fs",
                provider, _safe_error_diagnostics(exc), attempt + 1, MAX_ATTEMPTS, delay,
            )
            if delay:
                time.sleep(delay)
    assert last_error is not None  # pragma: no cover
    raise last_error  # pragma: no cover


def _configured_call(req: dict[str, Any]) -> LLMResult:
    """Plan A puis Plan B : chaque fournisseur a au plus une relance transitoire."""
    primary = get_provider()
    fallback_raw = os.getenv("LLM_FALLBACK_PROVIDER", "").strip()
    fallback = _normalize_provider(fallback_raw) if fallback_raw else ""

    def bump(name: str) -> None:
        with _usage_lock:
            setattr(USAGE, name, getattr(USAGE, name) + 1)

    if not _provider_is_configured(primary):
        if fallback and fallback != primary and _provider_is_configured(fallback):
            logger.warning("Provider principal %s non configuré : activation du fallback %s", primary, fallback)
            bump("fallback_attempts")
            try:
                result = _call_provider_with_retry(fallback, req)
            except Exception:
                bump("fallback_failures")
                raise
            bump("fallback_successes")
            return result
        raise AgentUnavailableError(
            f"Configuration ou clé API manquante pour le fournisseur principal: {primary}"
        )

    try:
        return _call_provider_with_retry(primary, req)
    except Exception as primary_error:
        bump("primary_failures")
        if not _is_retryable(primary_error):
            raise
        if not fallback or fallback == primary:
            raise
        if not _provider_is_configured(fallback):
            raise AgentUnavailableError(
                f"Le fournisseur principal {primary} est indisponible et le fallback {fallback} n'est pas configuré"
            ) from primary_error

        logger.warning(
            "Plan A indisponible (%s) : tentative du Plan B %s",
            _safe_error_diagnostics(primary_error), fallback,
        )
        bump("fallback_attempts")
        try:
            result = _call_provider_with_retry(fallback, req)
        except Exception as fallback_error:
            bump("fallback_failures")
            logger.error(
                "Plan B %s indisponible (%s)",
                fallback, _safe_error_diagnostics(fallback_error),
            )
            raise AgentUnavailableError(
                f"Plan A et Plan B indisponibles ({type(primary_error).__name__}, {type(fallback_error).__name__})"
            ) from fallback_error
        bump("fallback_successes")
        return result


def _is_retryable(exc: BaseException) -> bool:
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code >= 500 or exc.code in (408, 429)

    if isinstance(exc, urllib.error.URLError):
        return True

    if isinstance(exc, (TimeoutError, ConnectionError, ssl.SSLError)):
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
        _log_usage(fn, role, res.model or req["model"], res, ms)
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
        provider = res.provider or get_provider()
        p = USAGE.by_provider.setdefault(
            provider, {"calls": 0, "input_tokens": 0, "output_tokens": 0, "latency_ms_total": 0}
        )
        p["calls"] += 1
        p["input_tokens"] += res.input_tokens
        p["output_tokens"] += res.output_tokens
        p["latency_ms_total"] += int(round(ms))
    logger.info(
        "fn=%s role=%s provider=%s upstream_provider=%s model=%s input_tokens=%d output_tokens=%d latency_ms=%.0f prompt_version=%s",
        fn, role, res.provider or get_provider(), res.upstream_provider or "", model,
        res.input_tokens, res.output_tokens, ms, PROMPT_VERSION,
    )
