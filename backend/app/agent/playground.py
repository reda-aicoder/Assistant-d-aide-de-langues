"""Discuter avec l'agent dans le terminal.
python -m app.agent.playground --scenario restaurant-fr --level A2
Commandes : /aide  /traduire <mot>  /fin (récap)  /quit
"""
from __future__ import annotations

import argparse
import json

from .client import AgentUnavailableError
from .engine import generate_reply
from .helpers import suggest_replies, translate_word
from .levels import LEVELS, SEED_DIR
from .recap import generate_recap
from .schemas import ScenarioInfo, Turn

BUILTIN: dict[str, ScenarioInfo] = {
    "restaurant-fr": ScenarioInfo(
        title="Au restaurant", language="fr", description="L'élève commande un repas dans un restaurant. Tu es le serveur.",
        agent_instruction="Tu es Marc, serveur dans une brasserie. Propose le menu, prends la commande, demande la boisson puis le dessert.",
        opening_message="Bonjour ! Bienvenue au restaurant. Vous êtes combien ?",
        vocabulary=["menu", "addition", "boisson", "entrée", "plat", "dessert", "réserver"]),
    "restaurant-en": ScenarioInfo(
        title="At the restaurant", language="en", description="The student orders a meal. You are the waiter.",
        agent_instruction="You are Sam, a waiter in a small cafe. Offer the menu, take the order, ask about drinks and dessert.",
        opening_message="Hello! Welcome to our restaurant. How many people are you?",
        vocabulary=["menu", "bill", "drink", "starter", "main course", "dessert", "table"]),
}


def load_scenarios() -> dict[str, ScenarioInfo]:
    """Scénarios intégrés + backend/seed/scenarios.json (Karim Nouimi) s'il existe."""
    out = dict(BUILTIN)
    try:
        data = json.loads((SEED_DIR / "scenarios.json").read_text(encoding="utf-8"))
        data = data.get("scenarios", data) if isinstance(data, dict) else data
        for s in data:
            fields = {k: s[k] for k in ScenarioInfo.model_fields if k in s}
            out[s["slug"]] = ScenarioInfo(**fields)
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="restaurant-fr")
    ap.add_argument("--level", default="A2", choices=LEVELS)
    args = ap.parse_args()
    scenarios = load_scenarios()
    if args.scenario not in scenarios:
        raise SystemExit(f"Scénario inconnu. Disponibles : {', '.join(sorted(scenarios))}")
    sc = scenarios[args.scenario]
    history = [Turn(role="agent", text=sc.opening_message)]
    print(f"[{sc.title} / {args.level}]  AGENT: {sc.opening_message}")
    try:
        while True:
            msg = input("TOI: ").strip()
            if msg == "/quit":
                break
            if msg == "/aide":
                print("Suggestions:", suggest_replies(sc, args.level, history))
            elif msg.startswith("/traduire "):
                tgt = "en" if sc.language == "fr" else "fr"
                print("->", translate_word(msg.split(" ", 1)[1], sc.language, tgt, None))
            elif msg == "/fin":
                print(generate_recap(sc, args.level, history).model_dump_json(indent=2))
                break
            else:
                reply = generate_reply(sc, args.level, history, msg)
                history += [Turn(role="student", text=msg), Turn(role="agent", text=reply.text)]
                print(f"AGENT{' [FLAGGED]' if reply.flagged else ''}: {reply.text}")
    except AgentUnavailableError as exc:
        raise SystemExit(f"IA indisponible : {exc}")
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
