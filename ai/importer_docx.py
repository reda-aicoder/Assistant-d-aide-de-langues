"""Importe les documents de référence pédagogiques FR/EN/AR vers le JSON commun v5.

Exemples :
  python importer_docx.py ../../docs/Scenarios_longs_tous_niveaux.docx --langue fr
  python importer_docx.py ../../docs/Scenarios_English_all_levels.docx --langue en
  python importer_docx.py ../../docs/Scenarios_Arabic_all_levels.docx --langue ar

Les documents Word sont la source de vérité. Les champs source_phrase/source_correction
conservent les extraits originaux si une correction est développée en phrase complète.
"""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

BASE = Path(__file__).parent
DOSSIER = BASE / "scenarios"
NIVEAUX = ("A1", "A2", "B1", "B2")
LANGUES = {
    "fr": {"nom": "français", "locale": "fr-FR"},
    "en": {"nom": "anglais", "locale": "en-US"},
    "ar": {"nom": "arabe standard", "locale": "ar-SA"},
}

IDS = {
    "fr": {
        "au restaurant": "restaurant", "se presenter": "se_presenter", "a l'hopital": "hopital",
        "entretien d'embauche": "entretien", "gare / aeroport": "gare_aeroport",
        "demander son chemin": "chemin", "faire des achats": "achats", "donner son avis": "avis",
    },
    "en": {
        "at the restaurant": "restaurant", "introducing yourself": "se_presenter",
        "at the hospital": "hopital", "job interview": "entretien",
        "train station / airport": "gare_aeroport", "asking for directions": "chemin",
        "shopping": "achats", "giving your opinion": "avis",
    },
    "ar": {
        "في المطعم": "restaurant", "تقديم النفس": "se_presenter", "في المستشفى": "hopital",
        "مقابلة عمل": "entretien", "المحطة أو المطار": "gare_aeroport",
        "السؤال عن الطريق": "chemin", "التسوق": "achats", "إبداء الرأي": "avis",
    },
}

CATEGORIES = (
    "temps verbaux", "accord", "genre", "article", "préposition",
    "pronom", "subjonctif", "mot inexact", "registre", "faux ami",
)


def normaliser(txt: str) -> str:
    return re.sub(r"\s+", " ", (txt or "").replace("\u00a0", " ").replace("’", "'")).strip()


def cle_texte(txt: str) -> str:
    txt = unicodedata.normalize("NFKD", normaliser(txt)).casefold()
    return "".join(c for c in txt if not unicodedata.combining(c))


def blocs(document):
    for enfant in document.element.body.iterchildren():
        if enfant.tag == qn("w:p"):
            yield Paragraph(enfant, document)
        elif enfant.tag == qn("w:tbl"):
            yield Table(enfant, document)


def extraire_etapes(txt: str) -> list[str]:
    morceaux = re.split(r"\d+\)\s*", txt)
    return [normaliser(x).strip(" ;.") for x in morceaux if normaliser(x).strip(" ;.")]


def detecter_langue(langue: str) -> str:
    if langue not in LANGUES:
        raise ValueError("Langue attendue : fr, en ou ar")
    return langue


def champ_meta(txt: str, langue: str):
    """Retourne (champ, valeur), selon les libellés présents dans chaque Word."""
    motifs = {
        "fr": [
            ("objectif", r"Objectif\s*:\s*(.*)"),
            ("role_agent", r"Rôle de l.agent\s*:\s*(.*)"),
            ("etapes", r"Étapes du scénario\s*:\s*(.*)"),
            ("prompt_scenario", r"Prompt système[^:]*:\s*(.*)"),
            ("regles", r"Règles de l.agent à ce niveau\s*:\s*(.*)"),
        ],
        "en": [
            ("objectif", r"Objective\s*:\s*(.*)"),
            ("role_agent", r"Agent role\s*:\s*(.*)"),
            ("etapes", r"Scenario steps\s*:\s*(.*)"),
            ("prompt_scenario", r"System prompt[^:]*:\s*(.*)"),
            ("regles", r"Agent rules at this level\s*:\s*(.*)"),
        ],
        "ar": [
            ("objectif", r"الهدف\s*:\s*(.*)"),
            ("role_agent", r"دور الوكيل\s*:\s*(.*)"),
            ("etapes", r"مراحل السيناريو\s*:\s*(.*)"),
            ("prompt_scenario", r"الـ\s*prompt\s*الأساسي[^:]*:\s*(.*)"),
            ("regles", r"قواعد الوكيل في هذا المستوى\s*:\s*(.*)"),
        ],
    }
    for champ, motif in motifs[langue]:
        m = re.search(motif, txt, flags=re.I | re.S)
        if m:
            return champ, normaliser(m.group(1)).strip(' «»"')
    return None, None


def categorie_canonique(note: str, langue: str) -> str:
    x = cle_texte(note)
    if langue == "ar":
        mappings = [
            ("الزمن", "temps verbaux"), ("المطابقة", "accord"),
            ("التذكير", "genre"), ("التانيث", "genre"), ("التأنيث", "genre"),
            ("حرف الجر", "préposition"), ("المستوى اللغوي", "registre"),
            ("صيغة مهذبة", "registre"), ("اللفظ غير المناسب", "mot inexact"),
            ("الصيغة", "mot inexact"), ("الترتيب", "mot inexact"),
            ("الضمير", "pronom"), ("أداة التعريف", "article"),
        ]
        for mot, cat in mappings:
            if cle_texte(mot) in x:
                return cat
    else:
        mappings = [
            ("tense", "temps verbaux"), ("verb tense", "temps verbaux"),
            ("past simple", "temps verbaux"), ("present perfect", "temps verbaux"),
            ("conjugation", "temps verbaux"), ("agreement", "accord"),
            ("subject-verb", "accord"), ("plural", "accord"),
            ("gender", "genre"), ("article", "article"), ("preposition", "préposition"),
            ("pronoun", "pronom"), ("subjunctive", "subjonctif"),
            ("word choice", "mot inexact"), ("wrong word", "mot inexact"),
            ("word order", "mot inexact"), ("vocabulary", "mot inexact"),
            ("register", "registre"), ("polite", "registre"),
            ("false friend", "faux ami"), ("calque", "faux ami"),
        ]
        for mot, cat in mappings:
            if mot in x:
                return cat
    # fallback sur les catégories canoniques rédigées en français
    for cat in CATEGORIES:
        if cle_texte(cat) in x:
            return cat
    return "mot inexact"


def enlever_correct(phrase: str) -> str:
    # Les parenthèses des Word indiquent un commentaire (correct, صحيحة, etc.),
    # pas une partie de la réponse orale. On les retire avant l'appariement.
    motif = (
        r"\s*\((?=[^)]*(?:correct|مقبولة|صحيحة|إعادة صياغة|aucune erreur|other answers))"
        r"[^)]*\)\s*$"
    )
    return re.sub(motif, "", phrase, flags=re.I).strip()


def correspondance_phrase_complete(extrait: str, tours: list[dict]):
    """Retrouve la phrase complète dans les réponses de l'élève et son tour."""
    extrait_n = cle_texte(enlever_correct(extrait)).replace("…", "...")
    if not extrait_n or extrait_n in {"—", "-"}:
        return None
    parties = [p.strip() for p in extrait_n.split("...") if p.strip()]
    motif = ".*?".join(re.escape(p) for p in parties) if parties else ""
    for idx, tour in enumerate(tours):
        for phrase in re.split(r"(?<=[.!?؟])\s+", tour.get("eleve", "")):
            ph = normaliser(phrase)
            texte_n = cle_texte(ph)
            if extrait_n in texte_n or (motif and re.search(motif, texte_n, flags=re.I)):
                return idx, ph
    # Fallback robuste pour extraits et ponctuation accolée
    for idx, tour in enumerate(tours):
        eleve = normaliser(tour.get("eleve", ""))
        if extrait_n and extrait_n in cle_texte(eleve):
            return idx, eleve
    return None


def remplacer_extrait(phrase: str, extrait: str, correction: str) -> str:
    """Applique la correction au texte source en respectant autant que possible la casse."""
    if not extrait or not correction:
        return phrase
    # Remplacement insensible à la casse sans perdre la ponctuation autour.
    pattern = re.compile(re.escape(enlever_correct(extrait)), flags=re.I)
    resultat, n = pattern.subn(correction, phrase, count=1)
    if n:
        return resultat
    return phrase


def importer(chemin: str | Path, langue: str) -> list[dict]:
    langue = detecter_langue(langue)
    doc = Document(str(chemin))
    scenarios: list[dict] = []
    sc = None
    niveau = None

    for bloc in blocs(doc):
        if isinstance(bloc, Paragraph):
            texte = normaliser(bloc.text)
            if not texte:
                continue
            if langue == "fr":
                sm = re.match(r"Scénario\s*\d+\s*:\s*(.+)", texte, re.I)
                lm = re.search(r"Niveau\s*(A1|A2|B1|B2)", texte, re.I)
                correction_heading = texte.startswith("Corrections de fin")
            elif langue == "en":
                sm = re.match(r"Scenario\s*\d+\s*:\s*(.+)", texte, re.I)
                lm = re.search(r"Level\s*(A1|A2|B1|B2)", texte, re.I)
                correction_heading = texte.startswith("End-of-session corrections")
            else:
                sm = re.match(r"السيناريو\s*\d+\s*:\s*(.+)", texte)
                lm = re.search(r"المستوى\s*(A1|A2|B1|B2)", texte)
                correction_heading = texte.startswith("تصحيحات نهاية الجلسة")

            if sm:
                titre = sm.group(1).strip()
                sid = next((val for nom, val in IDS[langue].items() if cle_texte(nom) == cle_texte(titre)), None)
                if not sid:
                    raise ValueError(f"Titre de scénario non reconnu ({langue}) : {titre}")
                sc = {
                    "id": sid, "titre": titre, "langue": LANGUES[langue]["nom"],
                    "code_langue": langue, "locale": LANGUES[langue]["locale"],
                    "role_agent": "", "objectif": "", "etapes": [], "vocabulaire_cle": [],
                    "prompt_scenario": "", "regles_niveaux": {}, "ouverture": {},
                    "dialogues_modeles": {}, "corrections_modeles": {},
                    "points_positifs_modeles": {}, "source_document": Path(chemin).name,
                    "statut": "importé depuis le document de référence pédagogique fourni",
                }
                scenarios.append(sc)
                niveau = None
                continue
            if sc is None:
                continue
            if lm:
                niveau = lm.group(1).upper()
                continue
            if correction_heading:
                continue

            champ, valeur = champ_meta(texte, langue)
            if champ == "objectif":
                sc[champ] = valeur
            elif champ == "role_agent":
                sc[champ] = valeur.rstrip(".")
            elif champ == "etapes":
                sc[champ] = extraire_etapes(valeur)
            elif champ == "prompt_scenario":
                sc[champ] = valeur.strip()
            elif champ == "regles" and niveau:
                sc["regles_niveaux"][niveau] = valeur
                # Vocabulaire optionnel extrait seulement si une liste explicite est présente.
                if not sc["vocabulaire_cle"]:
                    vm = re.search(r"(?:Vocabulaire|Vocabulary|مفردات)\s*:\s*([^.!؟]+)", valeur, re.I)
                    if vm:
                        sc["vocabulaire_cle"] = [x.strip(" ،,؛;") for x in re.split(r"[,،؛;]", vm.group(1)) if x.strip(" ،,؛;")]
            continue

        if sc is None or not niveau or not bloc.rows:
            continue
        header = [normaliser(c.text) for c in bloc.rows[0].cells]
        header_n = [cle_texte(x) for x in header]
        # Dialogue table
        if any(x in header_n[0] for x in ("turn", "tour", "الدور")):
            if langue == "ar":
                agent_idx, eleve_idx = 1, 2
            else:
                agent_idx, eleve_idx = 1, 2
            tours = []
            for row in bloc.rows[1:]:
                cells = [normaliser(c.text) for c in row.cells]
                if len(cells) >= 3 and cells[agent_idx] and cells[eleve_idx]:
                    tours.append({"tour": cells[0], "agent": cells[agent_idx], "eleve": cells[eleve_idx]})
            if tours:
                sc["dialogues_modeles"][niveau] = tours
                sc["ouverture"][niveau] = tours[0]["agent"]
            continue

        # End corrections / positive points table
        is_correction = (
            any("student" in x or "phrase" in x or "جملة الطالب" in x for x in header_n)
            or (langue == "ar" and "التصحيح" in header[1])
        )
        if is_correction:
            erreurs, positifs = [], []
            for row in bloc.rows[1:]:
                cells = [normaliser(c.text) for c in row.cells]
                if len(cells) < 3:
                    continue
                source_phrase, source_correction, note = cells[0], cells[1], cells[2]
                note_n = cle_texte(note)
                if not source_phrase or source_phrase in ("—", "-"):
                    continue
                positif = (
                    "positive" in note_n or "point positif" in note_n or "ايجابي" in note_n
                    or source_correction in ("—", "-") and ("correct" in note_n or "صحيحة" in note_n)
                )
                if positif:
                    phrase_propre = enlever_correct(source_phrase)
                    trouve = correspondance_phrase_complete(phrase_propre, sc["dialogues_modeles"].get(niveau, []))
                    positifs.append({
                        "phrase": trouve[1] if trouve else ("" if phrase_propre.startswith("(") else phrase_propre),
                        "remarque": note,
                        "source_phrase": source_phrase,
                        "preuve_dialogue": bool(trouve),
                    })
                    continue
                if not source_correction or source_correction in ("—", "-"):
                    continue
                trouve = correspondance_phrase_complete(source_phrase, sc["dialogues_modeles"].get(niveau, []))
                if trouve:
                    idx, phrase_complete = trouve
                    correction_complete = remplacer_extrait(phrase_complete, source_phrase, source_correction)
                    phrase_finale = phrase_complete
                else:
                    phrase_finale = source_phrase
                    correction_complete = source_correction
                erreurs.append({
                    "phrase": phrase_finale,
                    "correction": correction_complete,
                    "categorie": categorie_canonique(note, langue),
                    "remarque": note,
                    "source_phrase": source_phrase,
                    "source_correction": source_correction,
                    "preuve_dialogue": bool(trouve),
                })
            sc["corrections_modeles"][niveau] = erreurs
            sc["points_positifs_modeles"][niveau] = positifs

    return scenarios


def valider_import(scenarios: list[dict]) -> list[str]:
    problemes = []
    ids = set()
    for sc in scenarios:
        if sc["id"] in ids:
            problemes.append(f"{sc['id']} : identifiant dupliqué")
        ids.add(sc["id"])
        for n in NIVEAUX:
            if not sc.get("prompt_scenario"):
                problemes.append(f"{sc['id']} : prompt_scenario manquant")
            if not sc.get("regles_niveaux", {}).get(n):
                problemes.append(f"{sc['id']} {n} : règles manquantes")
            if len(sc.get("dialogues_modeles", {}).get(n, [])) != 8:
                problemes.append(f"{sc['id']} {n} : dialogue absent ou différent de 8 tours")
            for err in sc.get("corrections_modeles", {}).get(n, []):
                if err["categorie"] not in CATEGORIES:
                    problemes.append(f"{sc['id']} {n} : catégorie invalide {err['categorie']}")
    if len(scenarios) != 8:
        problemes.append(f"8 scénarios attendus, {len(scenarios)} importés")
    return problemes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document")
    parser.add_argument("--langue", choices=LANGUES, required=True)
    parser.add_argument("--sortie", help="Répertoire de sortie (défaut scenarios/<langue>)")
    args = parser.parse_args()
    scenarios = importer(args.document, args.langue)
    erreurs = valider_import(scenarios)
    sortie = Path(args.sortie) if args.sortie else DOSSIER / args.langue
    sortie.mkdir(parents=True, exist_ok=True)
    for sc in scenarios:
        dest = sortie / f"{sc['id']}.json"
        dest.write_text(json.dumps(sc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        try:
            affichage = dest.relative_to(BASE)
        except ValueError:
            affichage = dest
        print(f"Écrit : {affichage}")
    print(f"\n{len(scenarios)} scénarios / langue={args.langue}")
    if erreurs:
        print("AVERTISSEMENTS :")
        for e in erreurs:
            print(" -", e)
        raise SystemExit(1)
    print("Import structurel : OK")


if __name__ == "__main__":
    main()
