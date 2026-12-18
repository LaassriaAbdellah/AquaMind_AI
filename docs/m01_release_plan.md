# Publication manuelle de M01 — préparée, en attente de validation

Proposition : `feat: add reproducible data pipeline and exploratory analysis`.

Périmètre : les quatre tâches M01, leurs preuves, scripts/modules réutilisables et tests ; configuration mensuelle et IDs barrages ; notebook source sans sorties ; dépendances facultatives notebook dans un lock distinct ; documentation/progression. La liste exacte est dans `docs/m01_commit_files.txt` (fichiers modifiés/non suivis non ignorés à la préparation). Données, exports, copie exécutée du notebook, fichiers runtime Jupyter et JavaScript Plotly généré restent sous les chemins ignorés `data/` et `artifacts/`.

**Ne pas exécuter avant validation explicite de M01.** Toutes les commandes sont à lancer personnellement dans le terminal PowerShell VS Code depuis la racine. L'agent n'effectue aucune opération Git modificatrice.

```powershell
git add --pathspec-from-file=docs/m01_commit_files.txt
git diff --cached --stat
git diff --cached --check
git commit -F docs/m01_commit_message.txt
git push origin HEAD
git rev-parse HEAD
```

Si des fichiers ont changé depuis la préparation, revoir la liste et les différences avant commit. En cas de rejet du push, ne pas forcer ; transmettre l'erreur. Le premier commit/push M00 a été confirmé par l'utilisateur, la configuration du distant n'est pas modifiée ici.

Après réussite du commit ET du push, confirmer leur résultat et communiquer le hash pour l'enregistrement réel dans PROGRESS.md. L'agent attend également une autorisation distincte avant de commencer M02-01. Aucun résultat de publication M01 n'est enregistré avant confirmation.
