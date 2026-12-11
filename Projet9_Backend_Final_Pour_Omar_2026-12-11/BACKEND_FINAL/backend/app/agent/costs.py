"""Estimation de coût selon le fournisseur actif.
Les tarifs n8n sont distincts des tarifs Gemini direct et doivent être confirmés
selon le fournisseur/modèle réellement exécuté dans le workflow.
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
    recap_in: int = 1603  # historical Gemini measurement: 32,050 / 20 recap calls
    recap_out: int = 284  # historical Gemini measurement: 5,686 / 20 recap calls


def _price(role: str, way: str) -> float:
    prefix = "N8N_PRICE" if client.get_provider() == "n8n" else "PRICE"
    name = f"{prefix}_{role.upper()}_{way.upper()}"
    value = os.getenv(name, "").strip()
    if not value:
        if prefix == "N8N_PRICE":
            raise RuntimeError(
                f"Coût n8n non estimable : renseigne {name} après confirmation "
                "du tarif du modèle upstream. Ne réutilise pas les prix Gemini."
            )
        raise RuntimeError(f"Définis {name} (USD / million de tokens)")
    try:
        price = float(value)
    except ValueError as exc:
        raise RuntimeError(f"{name} doit être un nombre USD / million de tokens") from exc
    if price < 0:
        raise RuntimeError(f"{name} ne peut pas être négatif")
    return price


def _cost(role: str, tin: float, tout: float) -> float:
    return (tin * _price(role, "in") + tout * _price(role, "out")) / 1_000_000


def estimate_session_cost(exchanges: int = 10, helps: int = 2, avg: Avg | None = None) -> float:
    # n8n must use real token usage from the active process; never reuse Gemini's
    # historical averages for an unknown upstream model.
    if avg is not None:
        a = avg
    elif client.get_provider() == "n8n":
        a = avg_from_usage()
    else:
        a = Avg()
    return (
        exchanges * _cost("dialogue", a.dialogue_in, a.dialogue_out)
        + helps * _cost("helper", a.helper_in, a.helper_out)
        + _cost("recap", a.recap_in, a.recap_out)
    )


def avg_from_usage() -> Avg:
    """Moyennes réelles à partir du cumul en mémoire (après une série d'essais live)."""
    if client.get_provider() == "n8n":
        required_functions = ("generate_reply", "suggest_replies", "generate_recap")
        missing = [name for name in required_functions if not client.USAGE.by_fn.get(name, {}).get("calls")]
        if client.USAGE.calls == 0 or client.USAGE.input_tokens + client.USAGE.output_tokens == 0 or missing:
            detail = ", ".join(missing) if missing else "compteurs de tokens absents"
            raise RuntimeError(
                "Coût n8n non estimable : usage incomplet (" + detail + "). "
                "Le workflow doit renvoyer prompt_tokens/completion_tokens et une session mesurée doit couvrir dialogue, aide et recap."
            )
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
    print(f"Coût estimé ({client.get_provider()}) d'une session (10 échanges) : {c:.5f} USD ; élève/jour (5 sessions) : {per_student_per_day(c):.5f} USD")
