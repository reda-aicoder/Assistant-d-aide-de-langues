# Résultats des tests — Adaptateur n8n / Gemini fallback

Date du contrôle de l'archive : 10 décembre 2026.

Environnement : Python 3.13.5, pytest 9.0.2, Pydantic 2.13.5.

Commandes exécutées depuis la racine du module IA :

```bash
python -m compileall -q app/agent tests/agent
python -m pytest tests/agent -q -rs
```

Résultat :

```text
95 passed, 4 skipped
```

Les 4 tests ignorés sont les tests Live existants qui sont désactivés par défaut. Le résultat inclut les 82 tests du module de référence et 13 tests ajoutés pour l'adaptateur n8n / fournisseurs / parcours simulé.

Les nouveaux tests vérifient :

- réponse texte du webhook ;
- sortie structurée JSON ;
- JSON fenced et JSON invalide ;
- en-tête d'authentification facultatif ;
- enveloppe quota transformée en HTTP 429 ;
- erreur 403 non récupérable ;
- n8n comme fournisseur sélectionné et dispatché ;
- Gemini fallback si n8n est non configuré ou échoue temporairement ;
- métadonnées fournisseur/modèle dans les logs d'usage ;
- parcours simulé des quatre fonctions IA via le client n8n.

## Ce qui n'a pas été testé

- Aucun appel live au Webhook n8n fourni par un tiers : autorisation du propriétaire à obtenir.
- Aucun test de quota live n'a été déclenché volontairement.
- Aucun résultat de métrique Precision/Recall/F1 n8n n'a été calculé dans ce contrôle.
- Le test SSL/timeout déjà rapporté sur le PC d'Anass doit être reproduit sur le réseau et le Backend de l'équipe. La vérification TLS ne doit jamais être désactivée.
- Les tests de cet archive doivent être relancés après intégration dans le Backend d'Anfer.

## Critères d'acceptation avant transfert à Omar

1. Tests IA et Backend passent dans le dépôt intégré.
2. Les quatre routes FastAPI appellent les quatre fonctions attendues.
3. Le workflow n8n autorisé renvoie une réponse texte et des objets JSON structurés conformes.
4. Les erreurs 429/5xx/timeouts déclenchent Gemini ; les erreurs 401/403 non.
5. Les erreurs de fournisseur deviennent HTTP 503 / `AGENT_UNAVAILABLE` quand les deux fournisseurs échouent.
6. Les logs indiquent provider, upstream_provider si fourni, model, tokens, latency et prompt version sans contenu sensible.
7. Les métriques n8n sont mesurées séparément avec fallback désactivé, sur le même jeu de dialogues annotés.
