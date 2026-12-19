# GitHub — procédure de remise à Reda et Omar

Base locale vérifiée : `4e9d792519e96cc044f2e30891a9651b78e42a36` (handoff précédent), issue du bundle de la conversation. L'archive de départ et le commit correspondent sur les fichiers suivis. Branche de cette révision : `feature/anfer-m2-validation`. Le nouveau SHA est dans `PROOFS/git-final.txt` et dans le bundle. Le dépôt distant et la branche `dev` réels ne sont pas accessibles ici ; aucune comparaison distante, aucun push, aucune PR n'a été effectué.

## Intégration sans écraser le travail de l'équipe
1. Vérifier `git status --short`, sauvegarder les changements de travail et identifier l'URL du dépôt autorisé. Ne pas remplacer le dépôt partagé par l'archive ou le bundle.
2. Depuis le clone réel propre, importer la branche locale depuis le bundle (`git fetch <chemin/Anfer_M2_Validation.bundle> refs/heads/feature/anfer-m2-validation:refs/heads/anfer-validation-local`).
3. `git fetch origin dev` puis examiner `git log --oneline --graph --all`, `git merge-base origin/dev anfer-validation-local`, `git diff origin/dev...anfer-validation-local`. Si les historiques ne partagent pas d'ancêtre ou que la base réelle diverge, ne pas forcer une fusion : examiner les fichiers et transposer les changements avec Reda. Les commits locaux précédents ne prouvent pas l'ascendance du vrai `dev`.
4. Créer une branche de travail depuis `origin/dev` selon l'accord de Reda, intégrer les changements validés après revue (cherry-pick ciblé uniquement si compatible), résoudre les conflits sans écraser `backend/app/agent/`, les seeds ou le Frontend. Rejouer les tests et les contrôles live sur la branche résultante.
5. `git diff --check`, `git diff --stat`, `git status --short` ; examiner `git diff --cached` et vérifier `.gitignore`. `.env`, `.env.*` sauf `.env.example`, `.venv/`, dumps, logs et `preuves/` doivent rester ignorés. Ne pas faire `git add .` dans un dépôt contenant des secrets ; ne jamais publier le dossier PROOFS brut, inspecter et joindre les preuves expurgées uniquement selon accord.
6. Après validation des accès et de la branche cible par Reda : `git push -u origin <branche-approuvée>` puis Pull Request vers `dev`. Donner le lien de PR, SHA final, diff, résultats et liste des points externes encore non validés.

La livraison locale inclut des modifications de validation et de sécurité sans changement des signatures IA, routes ou modèles. Anass et Omar doivent contrôler les décisions de sécurité antérieures. Une PR n'est pas créée tant que le dépôt, les droits et l'URL de PR n'ont pas été fournis.
