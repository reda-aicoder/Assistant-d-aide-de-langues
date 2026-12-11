"""Extraction et validation JSON tolérante avec une seule tentative de réparation."""
from __future__ import annotations

import json
import re
from typing import Callable


def extraire_json(texte: str):
    """Retire les fences éventuelles et extrait le premier objet/tableau JSON complet."""
    brut = (texte or "").strip()
    brut = re.sub(r"^```(?:json)?\s*", "", brut, flags=re.I)
    brut = re.sub(r"\s*```$", "", brut)
    debut_obj = brut.find("{")
    debut_tab = brut.find("[")
    debuts = [x for x in (debut_obj, debut_tab) if x >= 0]
    if not debuts:
        raise ValueError("Aucun objet/tableau JSON trouvé dans la réponse.")
    debut = min(debuts)
    ouvrants = []
    entre_guillemets = False
    echappe = False
    fermeture = {"}": "{", "]": "["}
    for i in range(debut, len(brut)):
        char = brut[i]
        if entre_guillemets:
            if echappe:
                echappe = False
            elif char == "\\":
                echappe = True
            elif char == '"':
                entre_guillemets = False
            continue
        if char == '"':
            entre_guillemets = True
        elif char in "{[":
            ouvrants.append(char)
        elif char in "}]":
            if not ouvrants or ouvrants[-1] != fermeture[char]:
                raise ValueError("Structure JSON déséquilibrée.")
            ouvrants.pop()
            if not ouvrants:
                return json.loads(brut[debut:i + 1])
    raise ValueError("JSON incomplet dans la réponse.")


def ask_json(system_prompt: str, messages: list[dict], ask_fn: Callable, max_retries: int = 1):
    """Appelle le LLM, parse JSON et réessaie une fois si la sortie est invalide."""
    conversation = list(messages)
    derniere_erreur = None
    for tentative in range(max_retries + 1):
        brut = ask_fn(system_prompt, conversation, json_mode=True)
        try:
            return extraire_json(brut)
        except (ValueError, json.JSONDecodeError) as exc:
            derniere_erreur = exc
            if tentative >= max_retries:
                break
            conversation = conversation + [
                {"role": "assistant", "content": brut},
                {
                    "role": "user",
                    "content": (
                        "Ta réponse précédente n'était pas un JSON valide ("
                        f"{exc}). Réponds à nouveau avec le même contenu sous forme de JSON strict, "
                        "sans Markdown ni texte avant ou après."
                    ),
                },
            ]
    raise ValueError(f"Réponse JSON invalide après {max_retries + 1} tentative(s) : {derniere_erreur}")
