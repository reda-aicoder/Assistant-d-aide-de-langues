"""Niveaux A1–B2 (profils) et taxonomie des erreurs.

Lit backend/seed/level_profiles.json et backend/seed/error_taxonomy.json (propriété de Karim Nouimi).
Si un fichier est absent ou illisible : valeurs provisoires ci-dessous (le plan l'autorise le Jour 2).
Le format exact des JSON de Karim n'étant pas figé, le chargeur est tolérant (voir _ALIASES).
"""
from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

logger = logging.getLogger("app.agent.levels")

SEED_DIR = Path(os.getenv("AGENT_SEED_DIR") or Path(__file__).resolve().parents[2] / "seed")
LEVELS = ("A1", "A2", "B1", "B2")
DEFAULT_LEVEL = "A2"


@dataclass(frozen=True)
class LevelProfile:
    level: str
    max_words_per_sentence: int
    max_sentences: int
    tenses: tuple[str, ...]
    vocabulary: str
    tone: str
    max_tokens: int  # plafond de sortie pour le dialogue (coût)


_DEFAULTS: dict[str, LevelProfile] = {
    "A1": LevelProfile("A1", 8, 3, ("present",), "very common everyday words only", "slow, warm, very simple", 100),
    "A2": LevelProfile("A2", 12, 4, ("present", "near future", "simple past"), "common everyday words", "friendly, simple", 140),
    "B1": LevelProfile("B1", 18, 5, ("present", "past", "future", "conditional (simple)"), "everyday + some less common words", "natural, friendly", 200),
    "B2": LevelProfile("B2", 25, 6, ("all common tenses", "subjunctive allowed"), "varied vocabulary, idioms allowed", "natural, nuanced", 260),
}

_ALIASES = {
    "max_words_per_sentence": ("max_words_per_sentence", "max_sentence_length", "max_words", "max_sentence_words"),
    "max_sentences": ("max_sentences", "sentences_max", "max_sentences_per_turn", "sentence_count"),
    "tenses": ("tenses", "allowed_tenses", "verb_tenses"),
    "vocabulary": ("vocabulary", "vocab", "vocabulary_level"),
    "tone": ("tone", "style"),
}


def _pick(raw: dict[str, Any], field: str) -> Any:
    for key in _ALIASES[field]:
        if key in raw and raw[key] not in (None, "", []):
            return raw[key]
    return None


def _as_text(v: Any) -> str:
    if isinstance(v, str):
        return v
    if isinstance(v, dict):
        return "; ".join(_as_text(x) for x in v.values())
    if isinstance(v, (list, tuple)):
        return ", ".join(_as_text(x) for x in v)
    return str(v)


def _build_profile(level: str, raw: dict[str, Any]) -> LevelProfile:
    d = _DEFAULTS[level]
    try:
        words = int(_pick(raw, "max_words_per_sentence") or d.max_words_per_sentence)
        sents = int(_pick(raw, "max_sentences") or d.max_sentences)
    except (TypeError, ValueError):
        words, sents = d.max_words_per_sentence, d.max_sentences
    tenses = _pick(raw, "tenses")
    tenses_t = tuple(t.strip() for t in _as_text(tenses).split(",") if t.strip()) if tenses else d.tenses
    return LevelProfile(
        level, words, sents, tenses_t,
        _as_text(_pick(raw, "vocabulary") or d.vocabulary),
        _as_text(_pick(raw, "tone") or d.tone),
        d.max_tokens,
    )


@lru_cache(maxsize=1)
def load_level_profiles() -> dict[str, dict[str, LevelProfile]]:
    """Charge les profils par langue (fr/en), avec compatibilité ancien format plat."""
    profiles: dict[str, dict[str, LevelProfile]] = {
        lang: dict(_DEFAULTS) for lang in ("fr", "en")
    }
    path = SEED_DIR / "level_profiles.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        logger.info("level_profiles.json absent : profils provisoires utilisés")
        return profiles
    except (OSError, ValueError) as exc:
        logger.warning("level_profiles.json illisible (%s) : profils provisoires utilisés", exc)
        return profiles

    if isinstance(data, dict) and "levels" in data:
        data = data["levels"]

    if isinstance(data, dict) and any(str(k).lower() in ("fr", "en") for k in data):
        for lang in ("fr", "en"):
            lang_data = data.get(lang, data.get(lang.upper(), {}))
            if isinstance(lang_data, dict):
                for level, raw in lang_data.items():
                    level = str(level).upper()
                    if level in LEVELS and isinstance(raw, dict):
                        profiles[lang][level] = _build_profile(level, raw)
    else:
        items: list[tuple[str, dict]] = []
        if isinstance(data, dict):
            items = [(str(k).upper(), v) for k, v in data.items() if isinstance(v, dict)]
        elif isinstance(data, list):
            items = [(str(v.get("level", v.get("code", ""))).upper(), v) for v in data if isinstance(v, dict)]
        for level, raw in items:
            if level in LEVELS:
                built = _build_profile(level, raw)
                profiles["fr"][level] = built
                profiles["en"][level] = built
    return profiles


def get_profile(level: str, language: str | None = None) -> LevelProfile:
    level = (level or "").upper()
    lang = (language or "fr").lower()
    if lang not in ("fr", "en"):
        lang = "fr"
    profiles = load_level_profiles()
    return profiles[lang].get(level) or profiles[lang][DEFAULT_LEVEL]


# ---------- contrôle de longueur ----------
_SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+")
_WORD = re.compile(r"[\w'’\-]+", re.UNICODE)


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENT_SPLIT.split(text.strip()) if s.strip()]


def count_words(sentence: str) -> int:
    return len(_WORD.findall(sentence))


def check_length(text: str, level: str, language: str | None = None) -> bool:
    p = get_profile(level, language)
    sents = split_sentences(text)
    return len(sents) <= p.max_sentences and all(count_words(s) <= p.max_words_per_sentence for s in sents)


def _cut_sentence(sentence: str, max_words: int) -> str:
    if count_words(sentence) <= max_words:
        return sentence
    end = "?" if sentence.rstrip().endswith("?") else "."
    words = sentence.split()
    kept = words[:max_words]
    cut = " ".join(kept).rstrip(" ,;:-–—!?.…")
    return cut + end


def truncate_clean(text: str, level: str, language: str | None = None) -> str:
    """Coupure propre : on garde des phrases entières (la question finale en priorité)."""
    p = get_profile(level, language)
    sents = split_sentences(text)
    if not sents:
        return text.strip()
    kept = sents[: p.max_sentences]
    if len(sents) > p.max_sentences and sents[-1].endswith("?") and sents[-1] not in kept:
        kept[-1] = sents[-1]
    return " ".join(_cut_sentence(s, p.max_words_per_sentence) for s in kept)


# ---------- taxonomie ----------
DEFAULT_TAXONOMY: dict[str, dict[str, str]] = {
    "G_CONJ": {"type": "grammar", "label": "Conjugaison"},
    "G_TENSE": {"type": "grammar", "label": "Choix du temps"},
    "G_AGREE": {"type": "grammar", "label": "Accord genre / nombre"},
    "G_ARTICLE": {"type": "grammar", "label": "Articles"},
    "G_PREP": {"type": "grammar", "label": "Prépositions"},
    "G_ORDER": {"type": "grammar", "label": "Ordre des mots"},
    "G_PRON": {"type": "grammar", "label": "Pronoms"},
    "G_NEG": {"type": "grammar", "label": "Négation"},
    "G_OTHER": {"type": "grammar", "label": "Autre (grammaire)"},
    "V_WRONG": {"type": "vocabulary", "label": "Mot inadapté"},
    "V_FALSEFRIEND": {"type": "vocabulary", "label": "Ami trompeur"},
    "V_REGISTER": {"type": "vocabulary", "label": "Registre"},
    "V_MISSING": {"type": "vocabulary", "label": "Mot manquant ou emprunté"},
    "V_OTHER": {"type": "vocabulary", "label": "Autre (vocabulaire)"},
}


@lru_cache(maxsize=1)
def load_taxonomy() -> dict[str, dict[str, str]]:
    path = SEED_DIR / "error_taxonomy.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return dict(DEFAULT_TAXONOMY)
    if isinstance(data, dict):
        data = data.get("categories") or data.get("taxonomy") or data.get("errors") or data
    result: dict[str, dict[str, str]] = {}
    entries = data.items() if isinstance(data, dict) else ((d.get("code"), d) for d in data if isinstance(d, dict))
    for code, raw in entries:
        if not isinstance(code, str) or not isinstance(raw, dict):
            continue
        typ = raw.get("type") or ("grammar" if code.startswith("G_") else "vocabulary")
        label = raw.get("label_fr") or raw.get("label") or raw.get("name_fr") or code
        result[code] = {"type": str(typ), "label": str(label)}
    return result or dict(DEFAULT_TAXONOMY)


def valid_codes() -> set[str]:
    return set(load_taxonomy())


def normalize_category(category: str, error_type: str) -> tuple[str, str]:
    """Retourne (type, category) cohérents ; code inconnu -> G_OTHER / V_OTHER."""
    code = (category or "").strip().upper()
    if code in valid_codes():
        return ("grammar" if code.startswith("G_") else "vocabulary"), code
    typ = "grammar" if code.startswith("G_") else "vocabulary" if code.startswith("V_") else error_type
    typ = typ if typ in ("grammar", "vocabulary") else "grammar"
    return typ, "G_OTHER" if typ == "grammar" else "V_OTHER"
