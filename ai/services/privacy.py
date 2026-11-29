"""Masquage préventif de données personnelles évidentes avant l'appel LLM.

Ce filtre est volontairement conservateur et ne remplace pas la validation côté frontend.
"""
import re

PATTERNS = [
    (re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), "[EMAIL]"),
    (re.compile(r"(?<!\w)(?:\+?\d[\d .()/-]{7,}\d)(?!\w)"), "[NUMERO]"),
    (re.compile(r"\bhttps?://\S+", re.I), "[LIEN]"),
]

PHRASES_SENSIBLES = [
    (re.compile(r"(je m'appelle|je m’appelle|mon nom est)\s+[\wÀ-ÿ'-]+(?:\s+[\wÀ-ÿ'-]+)?", re.I), r"\1 [NOM]"),
    (re.compile(r"(my name is|i am called)\s+[A-Za-z'-]+(?:\s+[A-Za-z'-]+)?", re.I), r"\1 [NAME]"),
    (re.compile(r"(اسمي|أنا أدعى)\s+[\u0600-\u06FF]+(?:\s+[\u0600-\u06FF]+)?"), r"\1 [اسم]"),
    (re.compile(r"(mon adresse est|j'habite au|j'habite à)\s+[^,.!?]+", re.I), r"\1 [ADRESSE]"),
    (re.compile(r"(my address is|i live at)\s+[^,.!?]+", re.I), r"\1 [ADDRESS]"),
    (re.compile(r"(عنواني هو|أسكن في العنوان)\s+[^،,.!?]+"), r"\1 [عنوان]"),
]


def anonymiser_message(message: str) -> str:
    texte = str(message or "")
    for motif, remplacement in PHRASES_SENSIBLES:
        texte = motif.sub(remplacement, texte)
    for motif, remplacement in PATTERNS:
        texte = motif.sub(remplacement, texte)
    return texte[:2000]
