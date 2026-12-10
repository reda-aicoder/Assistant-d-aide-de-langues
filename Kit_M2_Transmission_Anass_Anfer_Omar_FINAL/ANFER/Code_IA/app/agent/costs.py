"""Estimation du coût Gemini. Prix configurés en USD par million de tokens.
Les variables PRICE_<ROLE>_IN / PRICE_<ROLE>_OUT doivent correspondre au modèle
utilisé pour chaque rôle. Les valeurs dans .env.example sont les tarifs Standard Paid
publiés par Google ; le Free Tier éligible est facturé 0 dans les limites de quota.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from . import client


@dataclass
class Avg:
    """Moyennes de tokens par appel, à relever dans les logs (Jour 5 / 8)."""
    dialogue_in: int = 900  # provisional until measured on a real M2 session
    dialogue_out: int = 60  # provisional until measured on a real M2 session
    helper_in: int = 700  # provisional until measured on a real M2 session
    helper_out: int = 60  # provisional until measured on a real M2 session
    recap_in: int = 1603  # measured: 32,050 input tokens / 20 recap calls
    recap_out: int = 284  # measured: 5,686 output tokens / 20 recap calls


def _price(role: str, way: str) -> float:
    v = os.getenv(f"PRICE_{role.upper()}_{way.upper()}")
    if v is None:
        raise RuntimeError(f"Définis PRICE_{role.upper()}_{way.upper()} (USD / million de tokens)")
    return float(v)


def _cost(role: str, tin: float, tout: float) -> float:
    return (tin * _price(role, "in") + tout * _price(role, "out")) / 1_000_000


def estimate_session_cost(exchanges: int = 10, helps: int = 2, avg: Avg | None = None) -> float:
    a = avg or Avg()
    return (
        exchanges * _cost("dialogue", a.dialogue_in, a.dialogue_out)
        + helps * _cost("helper", a.helper_in, a.helper_out)
        + _cost("recap", a.recap_in, a.recap_out)
    )


def avg_from_usage() -> Avg:
    """Moyennes réelles à partir du cumul en mémoire (après une série d'essais live)."""
    d = client.USAGE.by_fn

    def m(fn: str, key: str, default: int) -> int:
        e = d.get(fn)
        return round(e[key] / e["calls"]) if e and e["calls"] else default

    return Avg(m("generate_reply", "input_tokens", 900), m("generate_reply", "output_tokens", 60),
               m("suggest_replies", "input_tokens", 700), m("suggest_replies", "output_tokens", 60),
               m("generate_recap", "input_tokens", 1500), m("generate_recap", "output_tokens", 600))


def per_student_per_day(session_cost: float, sessions: int = 5) -> float:
    return session_cost * sessions  # limite contractuelle : 5 sessions / élève / jour (20 messages max chacune)


if __name__ == "__main__":
    c = estimate_session_cost()
    print(f"Coût estimé d'une session (10 échanges) : {c:.5f} USD ; élève/jour (5 sessions) : {per_student_per_day(c):.5f} USD")
