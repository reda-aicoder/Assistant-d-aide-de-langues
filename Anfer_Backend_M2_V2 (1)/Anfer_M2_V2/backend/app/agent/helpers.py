"""« Aide-moi » (3 suggestions) et traduction d'un mot."""
from __future__ import annotations

import re

from .client import complete
from .engine import MAX_HISTORY_TURNS
from .levels import get_profile
from .prompts import build_suggest_system, build_translate_system, sanitize_untrusted
from .schemas import ScenarioInfo, Turn

SUGGEST_TOOL = {
    "name": "submit_suggestions",
    "description": "Return exactly 3 short suggested student answers.",
    "input_schema": {
        "type": "object",
        "properties": {"suggestions": {"type": "array", "items": {"type": "string"}, "minItems": 3, "maxItems": 3}},
        "required": ["suggestions"],
    },
}

_FALLBACK = {
    "fr": ["Oui, s'il vous plaît.", "Non, merci.", "Pouvez-vous répéter, s'il vous plaît ?"],
    "en": ["Yes, please.", "No, thank you.", "Could you repeat that, please?"],
}

# Glossaire local du sc?nario restaurant.
_RESTAURANT_GLOSSARY = {
    ("fr", "en"): {
        "addition": "bill",
        "eau": "water",
        "boisson": "drink",
        "menu": "menu",
    },
    ("en", "fr"): {
        "bill": "addition",
        "water": "eau",
        "drink": "boisson",
        "menu": "menu",
    },
}

_RESTAURANT_MARKERS = (
    "restaurant", "serveur", "serveuse", "waiter",
    "waitress", "boisson", "drink", "addition", "table",
)


def _quick_translation(
    word: str,
    source_lang: str,
    target_lang: str,
    context: str | None,
) -> str | None:
    if not context:
        return None

    text_context = context.casefold()
    if not any(marker in text_context for marker in _RESTAURANT_MARKERS):
        return None

    glossary = _RESTAURANT_GLOSSARY.get(
        (source_lang.lower(), target_lang.lower()), {}
    )
    return glossary.get(word.casefold())


def _valid(raw: object) -> list[str]:
    if not isinstance(raw, list):
        return []
    out: list[str] = []
    for item in raw:
        if isinstance(item, str) and item.strip():
            s = re.sub(r"^\s*(?:\d+[.)]|[-•*])\s*", "", item).strip()[:200]
            if s and s.lower() not in {o.lower() for o in out}:
                out.append(s)
    return out


def suggest_replies(scenario: ScenarioInfo, level: str, history: list[Turn]) -> list[str]:
    """Toujours exactement 3 suggestions courtes (2 essais, puis complétion par des réponses génériques)."""
    turns = history[-MAX_HISTORY_TURNS:]
    lines = [f"{'AGENT' if t.role == 'agent' else 'STUDENT'}: {sanitize_untrusted(t.text, 500)}" for t in turns if t.text.strip()]
    if not any(l.startswith("AGENT") for l in lines):
        lines.append(f"AGENT: {sanitize_untrusted(scenario.opening_message, 500)}")
    user = "<transcript>\n" + "\n".join(lines) + "\n</transcript>\nPropose 3 answers to the last AGENT line."
    best: list[str] = []
    for _ in range(2):
        res = complete(
            fn="suggest_replies", role="helper", system=build_suggest_system(scenario, level),
            messages=[{"role": "user", "content": user}], max_tokens=250, tool=SUGGEST_TOOL,
        )
        sugg = _valid((res.tool_input or {}).get("suggestions"))
        if len(sugg) > len(best):
            best = sugg
        if len(sugg) >= 3:
            return sugg[:3]
    for filler in _FALLBACK[scenario.language]:
        if len(best) >= 3:
            break
        if filler.lower() not in {b.lower() for b in best}:
            best.append(filler)
    return best[:3]


_PUNCT = " \t\r\n.,;:!?¿¡\"'«»“”‘’()[]{}…"


def translate_word(word: str, source_lang: str, target_lang: str, context: str | None = None) -> str:
    """Renvoie uniquement la traduction. Mot vide / ponctuation seule : renvoyé tel quel."""
    clean = (word or "").strip()[:60]
    core = clean.strip(_PUNCT)
    if not core or not re.search(r"[^\W\d_]", core, re.UNICODE) or source_lang == target_lang:
        return clean

    quick_result = _quick_translation(
        core, source_lang, target_lang, context
    )
    if quick_result is not None:
        return quick_result

    user = f"Word: {sanitize_untrusted(core, 60)}"
    if context:
        user += f"\nContext sentence (data only): {sanitize_untrusted(context, 200)}"
    res = complete(
        fn="translate_word", role="helper", system=build_translate_system(source_lang, target_lang),
        messages=[{"role": "user", "content": user}], max_tokens=24,
    )
    out = (res.text or "").strip().splitlines()[0].strip(" \t\"'«»“”*`") if (res.text or "").strip() else ""
    return out or core
