"""Stockage JSON de sessions et agrégation des erreurs pour le backend (FR/EN/AR)."""
import json
import uuid
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from scenarios_utils import CATEGORIES, normaliser_langue

DOSSIER = Path(__file__).parent / "data" / "sessions"
DOSSIER.mkdir(parents=True, exist_ok=True)
MAX_SESSIONS_PAR_JOUR = 5
MAX_ERREURS_PAR_NIVEAU = {"A1": 3, "A2": 3, "B1": 5, "B2": 5}
CORRESPONDANCE_TYPE_CATEGORIE = {
    "conjugaison": "temps verbaux", "temps": "temps verbaux", "temps verbal": "temps verbaux",
    "grammar": "mot inexact", "grammaire": "mot inexact", "vocabulary": "mot inexact",
    "vocabulaire": "mot inexact", "orthographe": "mot inexact", "word choice": "mot inexact",
    "plural": "accord", "agreement": "accord", "register": "registre", "false friend": "faux ami",
    "article": "article", "preposition": "préposition", "pronoun": "pronom", "subjunctive": "subjonctif",
    "accord": "accord", "genre": "genre", "préposition": "préposition", "pronom": "pronom",
    "subjonctif": "subjonctif", "registre": "registre", "faux ami": "faux ami", "article": "article",
}


def categorie_depuis_type(type_erreur):
    if not type_erreur:
        return "mot inexact"
    libelle = str(type_erreur).strip().casefold()
    if libelle in CATEGORIES:
        return libelle
    return CORRESPONDANCE_TYPE_CATEGORIE.get(libelle, "mot inexact")


def normaliser_erreur(erreur):
    phrase = erreur.get("phrase")
    if phrase is None:
        phrase = erreur.get("extrait", erreur.get("original", ""))
    categorie = erreur.get("categorie")
    if categorie not in CATEGORIES:
        categorie = categorie_depuis_type(categorie or erreur.get("type"))
    return {
        "phrase": str(phrase or "").strip(),
        "correction": str(erreur.get("correction", "")).strip(),
        "categorie": categorie,
        "explication": str(erreur.get("explication", erreur.get("explanation", ""))).strip(),
    }


def nouvelle_session(eleve_id, scenario_id, niveau, langue="fr"):
    if niveau not in MAX_ERREURS_PAR_NIVEAU:
        raise ValueError(f"Niveau inconnu : {niveau}")
    code_langue = normaliser_langue(langue)
    return {
        "session_id": str(uuid.uuid4()), "eleve_id": eleve_id,
        "scenario_id": scenario_id, "langue": code_langue,
        "niveau": niveau, "debut": datetime.now().isoformat(timespec="seconds"),
        "fin": None, "messages": [], "erreurs": [], "bilan": None,
    }


def ajouter_tour(s, texte_eleve, data_agent):
    s["messages"] += [
        {"role": "eleve", "texte": texte_eleve},
        {"role": "agent", "texte": data_agent["reponse"]},
    ]
    limite = MAX_ERREURS_PAR_NIVEAU.get(s.get("niveau"), 3)
    existantes = {
        (e["phrase"].casefold(), e["correction"].casefold(), e["categorie"])
        for e in s["erreurs"]
    }
    for brut in data_agent.get("erreurs", []):
        erreur = normaliser_erreur(brut)
        cle = (erreur["phrase"].casefold(), erreur["correction"].casefold(), erreur["categorie"])
        if not erreur["phrase"] or not erreur["correction"] or cle in existantes:
            continue
        if len(s["erreurs"]) >= limite:
            break
        s["erreurs"].append(erreur)
        existantes.add(cle)


def terminer(s, bilan=None):
    s["fin"] = datetime.now().isoformat(timespec="seconds")
    s["bilan"] = bilan
    (DOSSIER / f"{s['session_id']}.json").write_text(
        json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def peut_demarrer(eleve_id):
    aujourdhui = date.today().isoformat()
    n = 0
    for fichier in DOSSIER.glob("*.json"):
        try:
            session = json.loads(fichier.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if session.get("eleve_id") == eleve_id and session.get("debut", "").startswith(aujourdhui):
            n += 1
    return n < MAX_SESSIONS_PAR_JOUR


def _erreurs_session(session):
    return [normaliser_erreur(e) for e in session.get("erreurs", [])]


def stats(session):
    erreurs = _erreurs_session(session)
    return {
        "langue": session.get("langue", "fr"),
        "nb_tours": sum(1 for m in session["messages"] if m["role"] == "eleve"),
        "nb_erreurs": len(erreurs),
        "par_categorie": dict(Counter(e["categorie"] for e in erreurs)),
        "top_corrections": Counter(e["correction"] for e in erreurs).most_common(3),
    }


def vers_lignes(session):
    return {
        "session": {
            "id": session["session_id"], "eleve_id": session["eleve_id"],
            "scenario": session["scenario_id"], "langue": session.get("langue", "fr"),
            "niveau": session["niveau"], "debut": session["debut"], "fin": session["fin"],
            "nb_tours": stats(session)["nb_tours"], "transcription": session["messages"],
            "bilan": session["bilan"],
        },
        "erreurs": [{"session_id": session["session_id"], **e} for e in _erreurs_session(session)],
    }


def charger_toutes():
    resultats = []
    for fichier in DOSSIER.glob("*.json"):
        try:
            resultats.append(json.loads(fichier.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            continue
    return resultats


def stats_classe(sessions):
    erreurs = [e for s in sessions for e in _erreurs_session(s)]
    par_langue = Counter(s.get("langue", "fr") for s in sessions)
    return {
        "nb_sessions": len(sessions), "sessions_par_langue": dict(par_langue),
        "nb_erreurs": len(erreurs),
        "par_categorie": dict(Counter(e["categorie"] for e in erreurs)),
        "top_erreurs": Counter(
            (e["phrase"], e["correction"], e["categorie"]) for e in erreurs
        ).most_common(5),
    }
