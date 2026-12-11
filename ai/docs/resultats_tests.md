# Statut des tests — version 5 trilingue

## Résultats locaux exécutés

- `python -m compileall .` : réussi.
- `python valider_scenarios.py` : 24/24 JSON valides (8 scénarios × 3 langues, chacun avec A1–B2 et 8 tours par niveau). La validation a aussi signalé 23 anomalies de correspondance dans les tables de points positifs / corrections sources ; elles sont listées dans la sortie de validation et les cas sans preuve de dialogue sont exclus des tests automatiques.
- `python -m unittest discover -s tests -v` : 15 tests réussis.
- `python test_niveaux.py --dry-run --toutes-langues` : 181 cas préparés, 0 appel réseau. Voir `preparation_tests_v5.md`.

**Aucun appel Gemini ou Claude n'a été exécuté pendant la préparation de cette archive.** Aucun résultat de performance, de qualité du modèle ou de quota n'est revendiqué. Les tests STT/TTS sur appareils et l'intégration FastAPI réelle restent à effectuer par l'équipe.

## Commandes de vérification locale

Depuis `backend/ai/` :

```powershell
python -m compileall .
python valider_scenarios.py
python -m unittest discover -s tests -v
python test_niveaux.py --dry-run --toutes-langues
```

## Tests réels après configuration

Après avoir créé/renouvelé la clé dans Google AI Studio et l'avoir renseignée dans `.env` :

```powershell
python agent.py restaurant A1 --langue fr
python agent.py restaurant A1 --langue en
python agent.py restaurant A1 --langue ar
python test_niveaux.py
```

Le script de test attend 7 secondes entre les appels. Il enregistre seulement les réponses réellement reçues. Une erreur réseau ou fournisseur n'est jamais présentée comme un résultat pédagogique.
