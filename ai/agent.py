"""Agent d'aide en langues trilingue (FR/EN/AR) — Projet 9, v5.

Usage : python agent.py restaurant A1 --langue fr
L'agent ne connaît aucun SDK fournisseur : tout passe par services/llm.py.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from scenarios_utils import CATEGORIES, LANGUES, charger_scenario, lister_scenarios, normaliser_langue, ouverture_pour_niveau
from services.llm import ask_llm
from services.json_utils import ask_json
from services.privacy import anonymiser_message

BASE = Path(__file__).parent
try:
    from dotenv import load_dotenv
    load_dotenv(BASE / ".env")
except ImportError:
    pass

MAX_TOURS = 12
NIVEAUX = ("A1", "A2", "B1", "B2")
MODEL = os.getenv("GEMINI_MODEL", "non configuré")  # affichage du modèle configuré pour les rapports


class Erreur(BaseModel):
    phrase: str
    correction: str
    categorie: Literal[
        "temps verbaux", "accord", "genre", "article", "préposition",
        "pronom", "subjonctif", "mot inexact", "registre", "faux ami",
    ]
    explication: str


class ReponseAgent(BaseModel):
    reponse: str
    erreurs: list[Erreur] = Field(default_factory=list)


def charger_config():
    return json.loads((BASE / "config.json").read_text(encoding="utf-8"))


def max_erreurs_niveau(niveau, cfg=None):
    if niveau not in NIVEAUX:
        raise ValueError(f"Niveau inconnu : {niveau}. Valeurs possibles : {', '.join(NIVEAUX)}")
    cfg = cfg or charger_config()
    return int(cfg["niveaux"][niveau].get("max_erreurs", 3 if niveau in ("A1", "A2") else 5))


def _template(nom: str) -> str:
    return (BASE / "prompts" / nom).read_text(encoding="utf-8")


def prompt_systeme(sc, niveau, cfg):
    if niveau not in NIVEAUX:
        raise ValueError(f"Niveau inconnu : {niveau}")
    code_langue = normaliser_langue(sc.get("code_langue", "fr"))
    niveau_cfg = cfg["niveaux"][niveau]
    prompt_scenario = (sc.get("prompt_scenario") or "").replace("{niveau}", niveau).replace("{level}", niveau)
    regles = sc.get("regles_niveaux", {}).get(niveau) or niveau_cfg["regles_agent"]
    ouverture = ouverture_pour_niveau(sc, niveau)
    vocabulaire = sc.get("vocabulaire_cle") or []
    exemples = [
        t.get("agent", "").strip()
        for t in sc.get("dialogues_modeles", {}).get(niveau, [])
        if t.get("agent", "").strip()
    ][:3]
    exemples_txt = "\n".join(f"- {ligne}" for ligne in exemples) or "- Aucun exemple fourni."
    consignes = sc.get("consignes_supplementaires") or "Aucune."
    langue_aide = cfg.get("langue_explication", "français simple")
    template = _template("conversation_rules.txt")
    for token, valeur in {
        "{LANGUE}": sc["langue"], "{NIVEAU}": niveau,
        "{MAX_MOTS}": str(niveau_cfg["max_mots"]), "{LANGUE_AIDE}": langue_aide,
        "{CATEGORIES}": ", ".join(CATEGORIES), "{MAX_ERREURS}": str(max_erreurs_niveau(niveau, cfg)),
    }.items():
        template = template.replace(token, valeur)
    return f"""{prompt_scenario}

FICHE DU SCÉNARIO
- Langue : {sc['langue']} ({code_langue}).
- Niveau : {niveau} ({niveau_cfg['description']}).
- Titre : {sc['titre']}.
- Rôle de l'agent : {sc['role_agent']}.
- Objectif : {sc['objectif']}.
- Étapes : {' → '.join(sc['etapes'])}.
- Vocabulaire clé : {', '.join(vocabulaire) if vocabulaire else 'non spécifié'}.
- Ouverture de référence pour ce niveau : {ouverture}
- Consignes pédagogiques : {consignes}

RÈGLES DU DOCUMENT SOURCE POUR {niveau}
{regles}
Ces règles du document pédagogique priment sur les règles génériques.

EXEMPLES DE STYLE — RÉPLIQUES DE L'AGENT UNIQUEMENT
Les exemples montrent le niveau et le ton. Ne les récite pas : improvise naturellement.
{exemples_txt}

{template}
"""


def _normaliser_phrase_comparee(texte):
    texte = str(texte or "").replace("’", "'").replace("‘", "'")
    texte = re.sub(r"\s+", " ", texte).strip().casefold()
    return texte.strip(" .!?؟…\"'“”«»")


def _phrase_complete_du_message(phrase_modele, message):
    segments = re.split(r"(?<=[.!?؟])\s+", message.strip())
    cible = _normaliser_phrase_comparee(phrase_modele)
    for segment in segments:
        if cible and cible == _normaliser_phrase_comparee(segment):
            return segment.strip()
    # tolère les fins de phrase ou ponctuations omises par la reconnaissance vocale
    if cible and cible == _normaliser_phrase_comparee(message):
        return message.strip()
    return None


def _nettoyer_erreurs(erreurs, message, niveau, cfg):
    resultat, deja_vues = [], set()
    for item in erreurs[:max_erreurs_niveau(niveau, cfg)]:
        erreur = item.model_dump() if isinstance(item, BaseModel) else dict(item)
        phrase = _phrase_complete_du_message(str(erreur.get("phrase", "")).strip(), message)
        correction = str(erreur.get("correction", "")).strip()
        categorie = erreur.get("categorie")
        explication = str(erreur.get("explication", "")).strip()
        if not phrase or not correction or _normaliser_phrase_comparee(correction) == _normaliser_phrase_comparee(phrase):
            continue
        if categorie not in CATEGORIES:
            continue
        cle = (_normaliser_phrase_comparee(phrase), _normaliser_phrase_comparee(correction), categorie)
        if cle in deja_vues:
            continue
        deja_vues.add(cle)
        resultat.append({
            "phrase": phrase, "correction": correction, "categorie": categorie,
            "explication": explication or "Voici une formulation plus correcte.",
        })
    return resultat


def nouvelle_conversation(sc, niveau="A1"):
    ouverture = ouverture_pour_niveau(sc, niveau)
    if not ouverture:
        raise ValueError(f"Aucune ouverture disponible pour le niveau {niveau}.")
    return [{"role": "assistant", "content": ouverture}]


def tour(sc, niveau, historique, message):
    cfg = charger_config()
    if sum(1 for item in historique if item.get("role") == "user") >= MAX_TOURS:
        raise ValueError(f"Limite de {MAX_TOURS} tours atteinte pour cette session.")
    texte = anonymiser_message(message)
    if not texte.strip():
        raise ValueError("Le message est vide après validation.")
    historique.append({"role": "user", "content": texte})
    raw = ask_json(prompt_systeme(sc, niveau, cfg), historique, ask_llm, max_retries=1)
    donnees = ReponseAgent.model_validate(raw).model_dump()
    erreurs = _nettoyer_erreurs(donnees.get("erreurs", []), texte, niveau, cfg)
    reponse = str(donnees.get("reponse", "")).strip()
    if not reponse:
        raise ValueError("La réponse de l'agent est vide.")
    historique.append({"role": "assistant", "content": reponse})
    return {"reponse": reponse, "erreurs": erreurs}


def suggestions_aide(sc, niveau, historique=None):
    """Retourne exactement trois propositions de réponse dans la langue cible."""
    langue = sc["langue"]
    prompt = _template("help.txt").replace("{LANGUE}", langue).replace("{NIVEAU}", niveau).replace("{SCENARIO}", sc["titre"])
    contexte = list(historique or [])[-4:]
    contexte.append({"role": "user", "content": "Génère maintenant les trois réponses proposées."})
    data = ask_json(prompt, contexte, ask_llm, max_retries=1)
    reponses = data.get("reponses", []) if isinstance(data, dict) else []
    if not isinstance(reponses, list) or len(reponses) != 3 or not all(isinstance(x, str) and x.strip() for x in reponses):
        raise ValueError("Le service Help doit retourner exactement trois réponses textuelles.")
    return [x.strip() for x in reponses]


def traduire_mot(mot, langue_source, langue_cible="fr"):
    """Traduit un seul mot. Les codes source/cible peuvent être fr, en ou ar."""
    mot = str(mot or "").strip()
    if not mot or len(mot.split()) != 1:
        raise ValueError("Indique un seul mot à traduire.")
    src, dst = normaliser_langue(langue_source), normaliser_langue(langue_cible)
    prompt = _template("translate.txt")
    prompt = prompt.replace("{MOT}", mot).replace("{LANGUE_SOURCE}", LANGUES[src]).replace("{LANGUE_CIBLE}", LANGUES[dst])
    data = ask_json(prompt, [{"role": "user", "content": f"Traduis le mot : {mot}"}], ask_llm, max_retries=1)
    if not isinstance(data, dict) or not data.get("traduction"):
        raise ValueError("La traduction retournée est incomplète.")
    return data


def _point_positif(sc, niveau, messages):
    phrases_eleve = [
        m.get("content", m.get("texte", ""))
        for m in (messages or []) if m.get("role") in ("eleve", "student", "user")
        and m.get("content", m.get("texte", ""))
    ]
    texte_eleve = " ".join(phrases_eleve).casefold()
    for point in sc.get("points_positifs_modeles", {}).get(niveau, []):
        if point.get("preuve_dialogue") is False:
            continue
        phrase = (point.get("phrase") or "").strip()
        remarque = (point.get("remarque") or "").strip()
        if phrase and remarque:
            motif = ".*?".join(re.escape(part.strip()) for part in phrase.split("...") if part.strip())
            if motif and re.search(motif, texte_eleve, flags=re.IGNORECASE):
                return remarque[0].upper() + remarque[1:]
    return "Tu as participé à l'échange et tu as essayé de communiquer dans la langue étudiée."


def bilan(sc, niveau, erreurs, messages=None):
    limite = 3 if niveau in ("A1", "A2") else 5
    erreurs_finales, deja_vues = [], set()
    for e in erreurs or []:
        phrase = e.get("phrase", e.get("extrait", ""))
        correction = e.get("correction", "")
        categorie = e.get("categorie", e.get("type", "mot inexact"))
        if categorie == "conjugaison": categorie = "temps verbaux"
        if categorie in ("vocabulaire", "grammaire"): categorie = "mot inexact"
        if categorie not in CATEGORIES: categorie = "mot inexact"
        item = {"phrase": phrase, "correction": correction, "categorie": categorie, "explication": e.get("explication", "")}
        cle = (_normaliser_phrase_comparee(phrase), _normaliser_phrase_comparee(correction), categorie)
        if phrase and correction and cle not in deja_vues:
            deja_vues.add(cle)
            erreurs_finales.append(item)
        if len(erreurs_finales) >= limite:
            break
    return {"point_positif": _point_positif(sc, niveau, messages), "erreurs": erreurs_finales}


if __name__ == "__main__":
    import argparse
    from sessions import ajouter_tour, nouvelle_session, peut_demarrer, stats, terminer

    parser = argparse.ArgumentParser(description="Agent IA trilingue Projet 9")
    parser.add_argument("scenario", nargs="?", default="restaurant")
    parser.add_argument("niveau", nargs="?", default="A1", choices=NIVEAUX)
    parser.add_argument("--langue", default="fr", choices=("fr", "en", "ar"))
    args = parser.parse_args()

    eleve_id = 1  # identifiant anonyme de démonstration uniquement
    if not peut_demarrer(eleve_id):
        raise SystemExit("Limite de sessions par jour atteinte.")
    scenario = charger_scenario(args.scenario, args.langue)
    historique = nouvelle_conversation(scenario, args.niveau)
    session = nouvelle_session(eleve_id, args.scenario, args.niveau, args.langue)
    print(f"[{scenario['titre']} - {args.niveau} - {scenario['langue']}] (tape 'stop' pour finir)\nAgent :", historique[0]["content"])
    for _ in range(MAX_TOURS):
        message = input("Élève : ").strip()
        if message.lower() == "stop":
            break
        data = tour(scenario, args.niveau, historique, message)
        ajouter_tour(session, message, data)
        print("Agent :", data["reponse"])
    bilan_final = bilan(scenario, args.niveau, session["erreurs"], session["messages"])
    terminer(session, bilan_final)
    print("\n--- Bilan ---\n", json.dumps(bilan_final, ensure_ascii=False, indent=2))
    print("--- Stats ---\n", json.dumps(stats(session), ensure_ascii=False, indent=2))
