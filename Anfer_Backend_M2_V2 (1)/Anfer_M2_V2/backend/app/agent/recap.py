"""Récapitulatif d'erreurs : sortie structurée + validation Pydantic + vérification anti-hallucination."""
from __future__ import annotations

import re
import unicodedata
from typing import Any

from pydantic import ValidationError

from .client import complete
from .levels import normalize_category
from .prompts import build_recap_system, explanation_language, sanitize_untrusted
from .schemas import ErrorItem, Recap, ScenarioInfo, Turn

MAX_ERRORS = 8
MAX_STUDENT_TURNS_SENT = 40

RECAP_TOOL = {
    "name": "submit_recap",
    "description": "Return the structured recap of the student's session.",
    "input_schema": {
        "type": "object",
        "properties": {
            "summary": {"type": "string"},
            "encouragement": {"type": "string"},
            "strengths": {"type": "array", "items": {"type": "string"}},
            "tips": {"type": "array", "items": {"type": "string"}},
            "errors": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "type": {"type": "string", "enum": ["grammar", "vocabulary"]},
                        "category": {"type": "string"},
                        "original": {"type": "string"},
                        "correction": {"type": "string"},
                        "explanation": {"type": "string"},
                    },
                    "required": ["type", "category", "original", "correction", "explanation"],
                },
            },
        },
        "required": ["summary", "encouragement", "strengths", "tips", "errors"],
    },
}

_BANK = {
    "fr": ["Bravo, tu as osé parler, c'est le plus important !", "Bien joué : à chaque échange, tu progresses.", "Super, continue comme ça !"],
    "en": ["Well done, you dared to speak, and that is the most important thing!", "Nice work: you improve with every exchange.", "Great job, keep it up!"],
}
_MINIMAL_SUMMARY = {
    "fr": "Tu as pratiqué cette situation à l'oral. Chaque échange t'aide à progresser.",
    "en": "You practised this situation. Every exchange helps you improve.",
}

# Filet de sécurité (le prompt interdit déjà ces mots) : on les remplace plutôt que de les afficher.
_SUBS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bfaux (amis?)\b", re.I), r"\1 trompeur"),
    (re.compile(r"\bmauvais(?:e|es)?\b", re.I), "à améliorer"),
    (re.compile(r"\bnul(?:le|les|s)?\b", re.I), "à retravailler"),
    (re.compile(r"\b[ée]checs?\b", re.I), "essai"),
    (re.compile(r"\bfau(?:x|sse|sses)\b", re.I), "pas tout à fait juste"),
    (re.compile(r"\bwrong\b", re.I), "not quite right"),
    (re.compile(r"\bbad\b", re.I), "not ideal"),
    (re.compile(r"\bfail(?:ed|ure|s)?\b", re.I), "miss"),
    (re.compile(r"\b(?:terrible|awful|stupid)\b", re.I), "tricky"),
]
FORBIDDEN_PATTERN = re.compile("|".join(p.pattern for p, _ in _SUBS), re.I)


def soften(text: str) -> str:
    for pat, rep in _SUBS:
        text = pat.sub(rep, text)
    return text.strip()


def contains_forbidden(text: str) -> bool:
    return bool(FORBIDDEN_PATTERN.search(text))


def norm(text: str) -> str:
    t = unicodedata.normalize("NFKC", text or "").lower()
    t = re.sub(r"[’‘`´]", "'", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip(" \t\n.,;:!?¿¡\"«»“”…-–—")


def minimal_recap(scenario: ScenarioInfo, level: str, n_turns: int = 0) -> Recap:
    lang = explanation_language(level, scenario.language)
    return Recap(summary=_MINIMAL_SUMMARY[lang], encouragement=_BANK[lang][n_turns % len(_BANK[lang])],
                 strengths=[], tips=[], errors=[])


def _prepare(payload: dict[str, Any]) -> dict[str, Any]:
    """Indulgent sur le type : on le déduit du préfixe de la catégorie avant la validation."""
    errs = payload.get("errors")
    if isinstance(errs, list):
        for e in errs:
            if isinstance(e, dict):
                cat = str(e.get("category", "")).upper()
                if e.get("type") not in ("grammar", "vocabulary") and cat[:2] in ("G_", "V_"):
                    e["type"] = "grammar" if cat.startswith("G_") else "vocabulary"
    return payload


def _postprocess(recap: Recap, student_msgs: list[str], level: str, lang: str, stats: dict[str, int]) -> Recap:
    msgs_n = [norm(m) for m in student_msgs]
    seen: set[tuple[str, str]] = set()
    kept: list[ErrorItem] = []
    for e in recap.errors:
        stats["raw"] += 1
        o, c, x = e.original.strip(), e.correction.strip(), e.explanation.strip()
        if not o or not c or not x or norm(o) == norm(c):
            stats["dropped_invalid"] += 1
            continue
        if not any(norm(o) and norm(o) in m for m in msgs_n):  # l'original doit venir de l'élève, mot pour mot
            stats["dropped_not_found"] += 1
            continue
        typ, cat = normalize_category(e.category, e.type)
        key = (norm(o), cat)
        if key in seen:
            stats["dropped_duplicate"] += 1
            continue
        seen.add(key)
        kept.append(ErrorItem(type=typ, category=cat, original=o, correction=c, explanation=soften(x[:300])))
    if len(kept) > MAX_ERRORS:
        stats["dropped_over_limit"] += len(kept) - MAX_ERRORS
    bank = _BANK[lang]
    return Recap(
        summary=soften(recap.summary) or _MINIMAL_SUMMARY[lang],
        encouragement=soften(recap.encouragement) or bank[len(student_msgs) % len(bank)],
        strengths=[soften(s) for s in recap.strengths if s.strip()][:3],
        tips=[soften(s) for s in recap.tips if s.strip()][:3],
        errors=kept[:MAX_ERRORS],
    )


def generate_recap_with_stats(scenario: ScenarioInfo, level: str, history: list[Turn]) -> tuple[Recap, dict[str, int]]:
    stats = {"raw": 0, "dropped_invalid": 0, "dropped_not_found": 0, "dropped_duplicate": 0, "dropped_over_limit": 0, "fallback": 0}
    lang = explanation_language(level, scenario.language)
    student_msgs = [t.text.strip() for t in history if t.role == "student" and t.text.strip()]
    if not student_msgs:  # rien à analyser : pas d'appel IA
        return minimal_recap(scenario, level), stats
    lines = [
        f"{'AGENT' if t.role == 'agent' else 'STUDENT'}: {sanitize_untrusted(t.text, 600)}"
        for t in history[-(MAX_STUDENT_TURNS_SENT * 2):] if t.text.strip()
    ]
    user = "<transcript>\n" + "\n".join(lines) + "\n</transcript>"
    system = build_recap_system(scenario, level)
    for attempt in range(2):
        res = complete(
            fn="generate_recap", role="recap", system=system,
            messages=[{"role": "user", "content": user}], max_tokens=1800, tool=RECAP_TOOL,
        )
        if res.stop_reason == "max_tokens" or not isinstance(res.tool_input, dict):
            continue
        try:
            raw = Recap.model_validate(_prepare(res.tool_input))
        except ValidationError:
            continue
        return _postprocess(raw, student_msgs, level, lang, stats), stats
    stats["fallback"] = 1  # format invalide 2 fois : récap minimal valide plutôt qu'une exception
    return minimal_recap(scenario, level, len(student_msgs)), stats


def generate_recap(scenario: ScenarioInfo, level: str, history: list[Turn]) -> Recap:
    """Les pannes IA (AgentUnavailableError) remontent : l'API répond 503 et l'élève peut réessayer."""
    return generate_recap_with_stats(scenario, level, history)[0]
