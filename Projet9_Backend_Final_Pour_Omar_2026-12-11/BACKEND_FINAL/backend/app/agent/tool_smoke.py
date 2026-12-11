"""python -m app.agent.tool_smoke — vérifie une requête de sortie structurée."""
from __future__ import annotations

from . import client

TOOL = {
    "name": "submit_recap",
    "description": "Return a short structured recap for a language-learning dialogue.",
    "input_schema": {
        "type": "object",
        "properties": {
            "summary": {"type": "string"},
            "encouragement": {"type": "string"},
            "strengths": {"type": "array", "items": {"type": "string"}},
            "tips": {"type": "array", "items": {"type": "string"}},
            "errors": {"type": "array", "items": {"type": "object"}},
        },
        "required": ["summary", "encouragement", "strengths", "tips", "errors"],
    },
}


def main() -> int:
    result = client.complete(
        fn="structured_smoke", role="recap",
        system="Produce a concise structured recap. Do not invent student errors.",
        messages=[{"role": "user", "content": "The learner said: 'Je voudrais un café.' Return a short recap with empty errors."}],
        max_tokens=400, tool=TOOL,
    )
    if not isinstance(result.tool_input, dict):
        print("STRUCTURED OUTPUT: FAILED (tool_input absent or invalid)")
        return 2
    missing = [name for name in TOOL["input_schema"]["required"] if name not in result.tool_input]
    if missing:
        print("STRUCTURED OUTPUT: FAILED (missing fields: " + ", ".join(missing) + ")")
        return 2
    print("STRUCTURED OUTPUT: OK")
    print(f"provider={result.provider or client.get_provider()} model={result.model or 'not-reported'}")
    print("required_fields=5")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except client.AgentUnavailableError as exc:
        raise SystemExit(f"STRUCTURED OUTPUT: FAILED — {exc}")
