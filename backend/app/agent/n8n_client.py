"""Minimal n8n webhook adapter for Projet 9.

Expected webhook contract:
    POST {"prompt": "..."}
    -> {"provider": "...", "model": "...", "content": "...", "tried": {}}

Structured tool outputs are transported as JSON text in `content`.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any
from urllib.parse import urlparse


def build_prompt(req: dict[str, Any]) -> str:
    """Flatten the existing system/messages/tool contract into one prompt."""
    sections: list[str] = []
    system = str(req.get("system") or "").strip()
    if system:
        sections.append("SYSTEM INSTRUCTIONS\n" + system)

    tool = req.get("tool")
    if tool:
        contract = {
            "tool_name": tool.get("name", ""),
            "description": tool.get("description", ""),
            "input_schema": tool.get("input_schema", {}),
        }
        sections.append(
            "STRUCTURED OUTPUT CONTRACT\n"
            "You must follow this contract exactly. Return ONLY one valid JSON object, "
            "without Markdown fences, comments, or text before/after it.\n"
            + json.dumps(contract, ensure_ascii=False, separators=(",", ":"))
        )

    transcript: list[str] = ["CONVERSATION"]
    for message in req.get("messages") or []:
        if not isinstance(message, dict):
            continue
        role = str(message.get("role") or "user").upper()
        content = str(message.get("content") or "")
        transcript.append(f"[{role}]\n{content}")
    sections.append("\n\n".join(transcript))

    if tool:
        sections.append(
            "FINAL INSTRUCTION: Output only the JSON object matching the input schema. "
            "Do not wrap it in Markdown code fences."
        )
    return "\n\n---\n\n".join(sections)


def _parse_content(content: Any, expects_tool: bool) -> tuple[str, dict[str, Any] | None]:
    if not isinstance(content, str) or not content.strip():
        raise ValueError("n8n response has an empty or non-text 'content' field")

    if not expects_tool:
        return content.strip(), None

    raw = content.strip()
    # Be tolerant of a workflow/model that accidentally adds a JSON code fence.
    match = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", raw, flags=re.IGNORECASE | re.DOTALL)
    if match:
        raw = match.group(1).strip()

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("n8n tool response is not valid JSON") from exc
    if not isinstance(payload, dict):
        raise ValueError("n8n tool response must be a JSON object")
    return "", payload


def call_n8n(req: dict[str, Any]):
    """Call the webhook and convert its response to the project's LLMResult."""
    from .client import LLMResult, TIMEOUT_S

    url = os.getenv("N8N_WEBHOOK_URL", "").strip()
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise RuntimeError("N8N_WEBHOOK_URL must be a valid HTTPS URL")

    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    header_name = os.getenv("N8N_AUTH_HEADER_NAME", "").strip()
    header_value = os.getenv("N8N_AUTH_HEADER_VALUE", "").strip()
    if bool(header_name) != bool(header_value):
        raise RuntimeError("Configure both N8N_AUTH_HEADER_NAME and N8N_AUTH_HEADER_VALUE, or leave both empty")
    if header_name:
        headers[header_name] = header_value

    body = json.dumps({"prompt": build_prompt(req)}, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")

    try:
        with urllib.request.urlopen(request, timeout=float(os.getenv("N8N_TIMEOUT_S", str(TIMEOUT_S)))) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError:
        # Preserve the HTTP status: 429/5xx can trigger Gemini fallback; 401/403 cannot.
        raise

    if not isinstance(data, dict):
        raise ValueError("n8n response must be a JSON object")
    content = data.get("content")
    text, tool_input = _parse_content(content, expects_tool=bool(req.get("tool")))

    usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
    input_tokens = usage.get("prompt_tokens", usage.get("input_tokens", 0))
    output_tokens = usage.get("completion_tokens", usage.get("output_tokens", 0))

    return LLMResult(
        text=text,
        tool_input=tool_input,
        input_tokens=int(input_tokens or 0),
        output_tokens=int(output_tokens or 0),
        stop_reason=data.get("finish_reason"),
        provider="n8n",
        model=str(data.get("model") or os.getenv("N8N_MODEL_LABEL", "n8n-workflow")),
    )
