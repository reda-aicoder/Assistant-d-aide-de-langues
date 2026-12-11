# Rapport final — n8n Plan A + Gemini Plan B

**Date du run :** 11 décembre 2026  
**Prompt :** `1.1.0`  
**Échantillon :** 10 dialogues  
**Statut :** évaluation terminée ; métriques reprises de la sortie PowerShell fournie.

## Résultats principaux

| Mesure | Résultat |
|---|---:|
| Detection Precision | **88,9 %** |
| Detection Recall | **88,9 %** |
| Detection F1-score | **88,9 %** |
| Classification Accuracy | **75,0 %** (18/24 erreurs appariées) |
| Erreurs attendues | 27 |
| Erreurs affichées | 27 |
| Erreurs appariées | 24 |
| Faux positifs (FP) | 3 |
| Faux négatifs (FN) | 3 |
| Matrice de confusion | **14 × 14** |

La classification accuracy est calculée uniquement sur les 24 erreurs appariées ayant une catégorie de référence. Elle ne doit pas être présentée comme une accuracy binaire globale de détection.

## Vérifications techniques avant évaluation

- Tests unitaires : **102 passed, 4 skipped** (les 4 tests live sont désactivés dans l'exécution pytest par défaut).
- Vérification TLS n8n : **OK**, TLS 1.3, cipher `TLS_AES_256_GCM_SHA384`.
- Structured smoke : **OK**, provider `n8n`, modèle `openai/gpt-oss-120b`, 5 champs requis.
- Text smoke : **OK**, réponse `Bonjour !`, provider n8n.

## Répartition opérationnelle des appels

| Fournisseur | Appels réussis comptabilisés | Tokens entrée | Tokens sortie | Latence moyenne |
|---|---:|---:|---:|---:|
| n8n (Plan A) | 9 | 0 reporté | 0 reporté | 6 362,2 ms |
| Gemini (Plan B) | 3 | 4 790 | 992 | 5 767,3 ms |

- Total des appels réussis : 12.
- Échecs du Plan A : 3.
- Tentatives de fallback : 3.
- Fallbacks réussis : 3.
- Échecs du fallback : 0.

**Réserve sur les tokens n8n :** le rapport affiche 0 token côté n8n ; le workflow n'a apparemment pas renvoyé les champs `usage.prompt_tokens` et `usage.completion_tokens`. Cela ne signifie pas que les appels n8n n'ont consommé aucun token. Les chiffres Gemini sont ceux retournés dans le rapport.

## Qualité et interprétation

- Erreurs inventées avant filtre : 0,0 %.
- Erreurs affichées non appariées aux annotations : 11,1 %.
- Recaps contenant des mots interdits : 0.
- Des erreurs transitoires SSL/502 ont été observées sur n8n et un HTTP 503 transitoire sur Gemini ; les retries et le fallback ont permis de finir l'évaluation.

**Attention :** les scores décrivent le système combiné n8n principal + Gemini fallback. Ils ne doivent pas être attribués à n8n seul. L'échantillon est de 10 dialogues ; toute revendication de validation pédagogique officielle nécessite une revue par l'enseignant.

## Fichiers d'export

- `recap_eval_n8n_primary_gemini_fallback_10.json` : rapport détaillé et provenance des providers.
- `exports/category_confusion_matrix.csv` : matrice complète 14 × 14 ; lignes = catégorie attendue, colonnes = catégorie prédite.
- `exports/per_category_metrics.csv` : Precision / Recall / F1 par catégorie.
- `exports/detection_exceptions.csv` : faux positifs, faux négatifs et erreurs de catégorie.


## Disponibilité des pièces justificatives dans ce ZIP

Ce ZIP contient ce résumé des résultats du run de 10 dialogues, mais ne contient pas le JSON détaillé du run ni les trois exports CSV cités ci-dessus. Les valeurs sont donc reprises du compte rendu de l'évaluation communiqué le 11/12/2026 ; elles ne sont pas recalculées indépendamment à partir des dialogues dans cette livraison. Le résumé indique que les 10 dialogues ont été évalués : il ne faut pas présenter les 7 dialogues comme encore en attente sur la seule base de ce ZIP. Pour un audit reproductible, joindre le dossier `FINAL_RUN_2026-12-11` original avec les transcriptions annotées et les exports.
