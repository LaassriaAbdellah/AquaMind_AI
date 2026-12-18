# M01-01 — préparation des entrées du 18/12/2026

**Statut : VALIDE techniquement ; attente de validation utilisateur avant M01-02.** Jalon M01 NON_ATTEINT, une tâche sur quatre validée.

Le premier commit/push M00 est confirmé réussi par l'utilisateur. HEAD local lu en lecture seule : `534f511f121431d4d0cb48f7917ba649d268bc5e`. Le résultat distant repose sur cette confirmation, sans nouvelle tentative réseau. Aucune opération Git modificatrice par l'agent.

## Exécution réelle

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.data.prepare_raw
.\.venv\Scripts\python.exe -m pytest -q tests/test_prepare_raw.py
```

- Préparation : **PASS: 9 unchanged raw inputs (9 copied, 0 reused)**.
- Tests ciblés : **3 passed in 0.92s**. Copie fidèle sans modifier l'original, seconde copie réutilisée sans réécriture, source ou destination divergente refusée sans écrasement. Fixtures fictives isolées dans les tests.
- Manifest : `data/raw/manifest.json`, horodaté `2026-12-18T14:39:41.026900+00:00`, référence et SHA-256 de l'inventaire M00 conservés.
- Registre : `data/interim/source_registry.csv`, **9 lignes de fichiers** avec source, URL, licence déclarée, version inconnue si non établie, couverture, dates, SHA-256 et copie effectuée.
- Volume des copies sources : **6 787 827 octets**. C'est un volume de fichiers, pas une taille d'échantillon ML.

| Entrée | Effectif repris de M00 après égalité SHA-256 complète | Lecture M01-01 |
|---|---|---|
| NASA 1981–2024 | 16 071 lignes | En-tête et première ligne lus sur la copie |
| NASA 2000–2024 | 9 132 lignes | En-tête et première ligne lus sur la copie |
| Barrages CSV 2026 | 605 lignes, cinq barrages, 121 dates selon M00 | En-tête et première ligne lus sur la copie |
| Sentinel catalogue | 3 métadonnées, aucune bande raster | Trois dates lues ; produits tous datés du 30/05/2024 |
| Notice | Pas un dataset tabulaire | Copie intégrale préservée ; notice consultée pour la provenance |

Les effectifs CSV ne sont pas recomptés : leurs fichiers correspondent octet pour octet aux empreintes déjà auditées. Les deux historiques NASA se recouvrent, ils restent séparés à cette étape.

Les quatre XLSX ont été ouverts avec openpyxl en mode lecture seule ; cinq lignes sur huit colonnes lues par feuille : `Août_2026` (40 cellules non vides dans cet aperçu), `Sept_2026` (40), `Oct_2026` (26), `Nov_2026` (15). Ces nombres décrivent uniquement l'aperçu de lecture, pas les observations barrage–jour. Le rapprochement de toutes les dates/valeurs avec le CSV relève de M01-03. Un aperçu exploratoire initial des dimensions/en-têtes des XLSX a aussi été lu ; aucune feuille n'a été réécrite.

## Préservation et limites

Le ZIP d'origine reste absent selon l'état fourni ; la copie vérifiée des fichiers déjà décompressés suit l'adaptation M00. Noms et sous-dossier `barrages_sources/` conservés ; neuf sources `inputs/` et inventaire M00 inchangés. Avant toute copie, les sources et destinations existantes sont vérifiées ; une divergence arrête l'opération. Une nouvelle exécution peut recréer le manifest et le registre dérivés, mais ne remplace pas les copies sources existantes.

La notice accompagne les copies. ODbL et attribution ABH sont enregistrées ; les termes NASA renvoient à la politique de citation sans inventer une licence précise, et les termes non établis des métadonnées Sentinel/de la notice restent inconnus. `access_date=2026-12-18` désigne l'inspection locale M00, pas une collecte officielle. La couverture mensuelle des XLSX provient des noms documentés, pas d'une validation de toutes les dates de cellules. Données et registres locaux sont exclus de Git.

Aucun téléchargement, dépendance supplémentaire, normalisation, imputation, fusion, agrégation ou EDA. Aucune suite de tests M00 relancée. Les limites initiales restent : une maille météo, barrages août–novembre 2026 avec absence du 8 novembre, catalogue Sentinel sans pixels.

Fichiers livrés : `src/aquamind/data/prepare_raw.py`, `tests/test_prepare_raw.py`, présent rapport ; README, INTERVIEW_PREPARATION et PROGRESS mis à jour. Copies et métadonnées générées sous `data/`.

**Prochaine action exacte : attendre la validation explicite de M01-01, puis M01-02 — normaliser la météo.**
