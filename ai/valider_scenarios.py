"""Valide les trois corpus pédagogiques v5. Usage : python valider_scenarios.py"""
import json
from pathlib import Path

from scenarios_utils import CATEGORIES, DOSSIER, LANGUES, NIVEAUX, problemes

ok = True
ids_par_langue = {}
total = 0
anomalies_source = []
for langue in ("fr", "en", "ar"):
    dossier = DOSSIER / langue
    fichiers = sorted(dossier.glob("*.json")) if dossier.exists() else []
    ids_par_langue[langue] = {f.stem for f in fichiers}
    if len(fichiers) != 8:
        print(f"ERREUR {langue} : 8 scénarios attendus, {len(fichiers)} trouvés")
        ok = False
    for fichier in fichiers:
        total += 1
        try:
            scenario = json.loads(fichier.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"ERREUR {fichier} : JSON invalide ({exc})")
            ok = False
            continue
        soucis = problemes(scenario)
        if soucis:
            print(f"ERREUR {fichier.relative_to(DOSSIER)} : " + " ; ".join(soucis))
            ok = False
            continue
        for niveau, corrections in scenario.get("corrections_modeles", {}).items():
            for erreur in corrections:
                if erreur.get("preuve_dialogue") is False:
                    anomalies_source.append(
                        f"{langue}/{fichier.stem}/{niveau} : {erreur.get('source_phrase', erreur['phrase'])}"
                    )
        for niveau, points in scenario.get("points_positifs_modeles", {}).items():
            for point in points:
                if point.get("source_phrase") and point.get("preuve_dialogue") is False:
                    anomalies_source.append(
                        f"{langue}/{fichier.stem}/{niveau} : point positif non retrouvé ({point['source_phrase']})"
                    )
        print(f"OK {langue}/{fichier.stem} : 4 niveaux, 32 répliques, catégories conformes")

if ids_par_langue:
    reference = ids_par_langue.get("fr", set())
    for langue in ("en", "ar"):
        if ids_par_langue.get(langue, set()) != reference:
            print(f"ERREUR : les identifiants de {langue} ne correspondent pas au corpus FR")
            ok = False

print(f"\n{total}/24 fichiers JSON validés.")
print(f"{len(anomalies_source)} anomalie(s) de correspondance dans les documents sources :")
for item in anomalies_source:
    print("AVERTISSEMENT", item)
print("\nVALIDATION STRUCTURELLE :", "OK" if ok else "ÉCHEC")
raise SystemExit(0 if ok else 1)
