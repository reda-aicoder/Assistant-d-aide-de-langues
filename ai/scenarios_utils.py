"""Chargement et validation multilingue des scénarios du Projet 9 (v5)."""
import json
from pathlib import Path

BASE = Path(__file__).parent
DOSSIER = BASE / "scenarios"
NIVEAUX = ("A1", "A2", "B1", "B2")
LANGUES = {"fr": "français", "en": "anglais", "ar": "arabe standard"}
ALIASES_LANGUES = {
    "fr": "fr", "français": "fr", "francais": "fr",
    "en": "en", "anglais": "en", "english": "en",
    "ar": "ar", "arabe": "ar", "arabe standard": "ar", "العربية": "ar",
}
CATEGORIES = (
    "temps verbaux", "accord", "genre", "article", "préposition",
    "pronom", "subjonctif", "mot inexact", "registre", "faux ami",
)
REQUIS = {"id": str, "titre": str, "langue": str, "role_agent": str, "objectif": str, "etapes": list}


def normaliser_langue(langue="fr"):
    cle = str(langue or "fr").strip().casefold()
    if cle not in ALIASES_LANGUES:
        raise ValueError(f"Langue inconnue : {langue!r}. Choisir fr, en ou ar.")
    return ALIASES_LANGUES[cle]


def problemes(sc):
    """Retourne les problèmes structurels (une liste vide indique un JSON valide)."""
    p = []
    if not isinstance(sc, dict):
        return ["le scénario doit être un objet JSON"]
    for cle, typ in REQUIS.items():
        valeur = sc.get(cle)
        if valeur is None or valeur == "" or valeur == []:
            p.append(f"champ manquant ou vide : « {cle} »")
        elif not isinstance(valeur, typ):
            p.append(f"« {cle} » doit être de type {typ.__name__}")

    langue = sc.get("code_langue", "fr")
    if langue not in LANGUES:
        p.append(f"code_langue invalide : {langue!r}")

    ouverture = sc.get("ouverture")
    if isinstance(ouverture, str):
        if not ouverture.strip():
            p.append("« ouverture » ne peut pas être vide")
    elif isinstance(ouverture, dict):
        if not ouverture:
            p.append("« ouverture » doit contenir au moins une ouverture")
        for niveau, texte in ouverture.items():
            if niveau not in NIVEAUX or not isinstance(texte, str) or not texte.strip():
                p.append(f"« ouverture.{niveau} » doit être un texte non vide pour A1–B2")
    else:
        p.append("« ouverture » doit être une chaîne ou un objet par niveau")

    vocabulaire = sc.get("vocabulaire_cle", [])
    if vocabulaire is not None and not isinstance(vocabulaire, list):
        p.append("« vocabulaire_cle » doit être une liste lorsqu'il est fourni")
    elif isinstance(vocabulaire, list) and any(not isinstance(x, str) or not x.strip() for x in vocabulaire):
        p.append("« vocabulaire_cle » contient un élément vide ou non textuel")

    if any(not isinstance(x, str) or not x.strip() for x in sc.get("etapes", [])):
        p.append("« etapes » doit contenir uniquement des textes non vides")
    if "prompt_scenario" in sc and not isinstance(sc["prompt_scenario"], str):
        p.append("« prompt_scenario » doit être une chaîne")

    for cle in ("regles_niveaux", "dialogues_modeles", "corrections_modeles", "points_positifs_modeles"):
        valeur = sc.get(cle, {})
        if valeur is not None and not isinstance(valeur, dict):
            p.append(f"« {cle} » doit être un objet par niveau")
            continue
        if not isinstance(valeur, dict):
            continue
        for niveau, items in valeur.items():
            if niveau not in NIVEAUX:
                p.append(f"« {cle} » contient un niveau inconnu : {niveau}")
                continue
            if cle == "regles_niveaux":
                if not isinstance(items, str) or not items.strip():
                    p.append(f"« {cle}.{niveau} » doit être une chaîne non vide")
            elif cle == "dialogues_modeles":
                if not isinstance(items, list):
                    p.append(f"« {cle}.{niveau} » doit être une liste")
                    continue
                for i, tour in enumerate(items, 1):
                    if not isinstance(tour, dict) or not all(
                        isinstance(tour.get(c), str) and tour[c].strip() for c in ("agent", "eleve")
                    ):
                        p.append(f"« {cle}.{niveau}[{i}] » doit contenir agent et eleve")
            else:
                if not isinstance(items, list):
                    p.append(f"« {cle}.{niveau} » doit être une liste")
                    continue
                for i, item in enumerate(items, 1):
                    if not isinstance(item, dict):
                        p.append(f"« {cle}.{niveau}[{i}] » doit être un objet")
                        continue
                    if cle == "corrections_modeles":
                        for champ in ("phrase", "correction", "categorie"):
                            if not isinstance(item.get(champ), str) or not item[champ].strip():
                                p.append(f"« {cle}.{niveau}[{i}].{champ} » est obligatoire")
                        if item.get("categorie") not in CATEGORIES:
                            p.append(f"« {cle}.{niveau}[{i}].categorie » est invalide")
                    elif "remarque" in item and not isinstance(item["remarque"], str):
                        p.append(f"« {cle}.{niveau}[{i}].remarque » doit être une chaîne")

    for niveau in NIVEAUX:
        if isinstance(ouverture, dict) and niveau not in ouverture:
            p.append(f"ouverture manquante pour {niveau}")
        if niveau not in sc.get("regles_niveaux", {}):
            p.append(f"règles de niveau manquantes pour {niveau}")
        if len(sc.get("dialogues_modeles", {}).get(niveau, [])) != 8:
            p.append(f"dialogue {niveau} : 8 tours attendus")
    return p


def ouverture_pour_niveau(sc, niveau):
    ouverture = sc.get("ouverture")
    if isinstance(ouverture, str):
        return ouverture
    if isinstance(ouverture, dict):
        return ouverture.get(niveau) or ""
    return ""


def lister_scenarios(langue="fr"):
    langue = normaliser_langue(langue)
    dossier = DOSSIER / langue
    if dossier.exists():
        return sorted(f.stem for f in dossier.glob("*.json") if not f.stem.startswith("_"))
    # Compatibilité avec l'ancienne arborescence française v4.
    if langue == "fr":
        return sorted(f.stem for f in DOSSIER.glob("*.json") if not f.stem.startswith("_"))
    return []


def charger_scenario(sid, langue="fr"):
    langue = normaliser_langue(langue)
    fichier = DOSSIER / langue / f"{sid}.json"
    if not fichier.exists() and langue == "fr":
        fichier = DOSSIER / f"{sid}.json"  # ancien chemin v4
    if not fichier.exists():
        raise FileNotFoundError(
            f"Scénario introuvable : {sid!r} ({langue}). Disponibles : {', '.join(lister_scenarios(langue))}"
        )
    try:
        sc = json.loads(fichier.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{fichier.name} : JSON invalide ({exc})") from exc
    sc.setdefault("code_langue", langue)
    sc.setdefault("locale", {"fr": "fr-FR", "en": "en-US", "ar": "ar-SA"}[langue])
    problemes_json = problemes(sc)
    if problemes_json:
        raise ValueError(f"{fichier.name} : " + " ; ".join(problemes_json))
    return sc
