# M01-03 — normalisation barrages du 18/12/2026

**Statut : VALIDE techniquement ; attente validation utilisateur avant M01-04.** Jalon M01 NON_ATTEINT (3/4 tâches).

## Exécution et résultats

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.data.dams
.\.venv\Scripts\python.exe -m pytest -q tests/test_dams.py tests/test_contracts.py
```

Normalisation : **PASS** ; CSV exporté, relu, contrat validé et table relue comparée à la table calculée. Tests ciblés : **20 passed in 1.57s**, dont dix cas barrages et dix contrôles de contrats existants après ajout du contrat barrages dans le module partagé. Aucun ancien test d'environnement, copie brute ou météo relancé.

Tests barrages avec fixtures fictives isolées : unités et provenance conservées, doublons exacts supprimés et comptés, jour absent non imputé, dates invalides/doublons contradictoires/noms inconnus/sources inconnues/périodes incohérentes rejetés, sentinelle et numérique invalide laissés nulls, tolérance 0,01 vs 0,011 point, capacité nulle sans division et valeurs hors plage préservées avec signalement.

| Contrôle des données réelles | Résultat |
|---|---|
| Sortie | `data/interim/dam_observation.csv`, **605 lignes**, cinq barrages |
| Période | 2026-08-01 à 2026-11-30, dates ISO |
| Couverture | 121 dates observées sur 122 jours calendaires ; 121 lignes par barrage |
| Date absente | **2026-11-08 pour chacun des cinq barrages**, aucune ligne inventée |
| Doublons | 0 ligne exacte retirée ; 0 clé date–barrage dupliquée |
| Numériques | 0 manquant, sentinelle, numérique invalide ou infini dans les champs requis |
| Cohérence physique | Capacités positives/stables, réserves non négatives et ≤ capacité normale, taux dans [0,100] |
| Taux recalculé | 100 × réserve/capacité ; écart absolu maximal **0,009415109666932153 point** |
| Tolérance | 0,01 point de pourcentage ; **0 dépassement** |
| Qualité | 605 `ok` selon les contrôles implémentés, 0 `missing`, 0 `suspect` |

| Identifiant stable | Libellé source préservé | Capacité normale (Mm³) |
|---|---|---:|
| abou_el_abess_sebti | Abou El Abess Sebti | 22,37 |
| lalla_takerkoust | Lalla Takerkoust | 50,82 |
| mohamed_ben_slimane_el_jazouli | Sd Mohamed Ben Slimane El Jazouli | 12,31 |
| moulay_abderrahmane | Bge My abdrhmane | 58,99 |
| yacoub_el_mansour | Yacoub El Mansour | 57,45 |

Rapport local : `artifacts/reports/dam_normalization.json`, UTC `2026-12-18T14:58:03.647284+00:00` ; SHA-256 CSV produit : `18cd7d68485c01be34c8a44cd823187cde2251846a2234c792309299f96e5fd0`.

## Provenance, choix et limites

L'adaptation CSV et les quatre XLSX référencés correspondent aux cinq empreintes M00. Les références source sont contrôlées contre le registre M01-01, et chaque date du CSV appartient au mois déclaré pour son XLSX. Identifiants définis explicitement dans `configs/dams.toml`, noms d'origine conservés. Le registre existant conserve URL, licence ODbL/attribution et dates de provenance ; le rapport ajoute les hashes de cette exécution. Aucun original, copie brute ou registre existant modifié.

Pas de ré-extraction complète des XLSX : les preuves de lecture M01-01 sont réutilisées. Aucun doublon, anomalie physique ou écart de taux hors tolérance n'a nécessité de rapprochement cellule par cellule. Celui-ci n'est donc pas revendiqué : les valeurs nettoyées restent celles du CSV adapté fourni, avec leur provenance. Les contrôles ne démontrent pas l'exactitude hydrologique indépendante des sources.

Volumes conservés en millions de m³ ; taux publié conservé en %. Recalcul/différence dans des colonnes séparées, sans remplacement d'une donnée manquante. Valeurs finies suspectes conservées et signalées, jamais écrêtées. Le manque du 8 novembre figure dans la couverture, pas dans de fausses observations. Pas de coordonnées ajoutées, d'imputation, de fusion avec la météo, de prévision de réserve ou d'EDA anticipée.

Créés : `configs/dams.toml`, `src/aquamind/data/dams.py`, `tests/test_dams.py`, présent bilan. Modifiés : `src/aquamind/data/contracts.py`, `docs/data_contracts.md`, README.md, INTERVIEW_PREPARATION.md, PROGRESS.md. Aucune dépendance ajoutée, aucune opération Git modificatrice.

**Prochaine action exacte : attendre validation explicite de M01-03, puis M01-04 — produire l'EDA et les contrôles qualité.**
